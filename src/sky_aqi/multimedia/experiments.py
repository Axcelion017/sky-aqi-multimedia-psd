"""Bagian C Kommul: eksperimen 3x3 OFAT, PSNR/SSIM, dan bukti artefak (PIC: Arif).

Alur singkat:
1. Pilih sampel foto yang merata per sesi (kota + waktu).
2. Tiap foto dirusak dengan 9 konfigurasi, satu faktor berubah sekaligus (OFAT).
   Titik acuannya selalu sama: 224 px, PNG tanpa rugi, 256 level warna.
3. Ukur ukuran berkas, waktu, PSNR, SSIM, dan dua angka artefak.
4. Rata-ratakan per sesi dulu, baru antar sesi, supaya satu video tidak mendominasi.
"""

from __future__ import annotations

import io
import random
import time
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from sky_aqi.config import ProjectConfig
from sky_aqi.guardrails import assert_aligned_image_dimensions
from sky_aqi.interfaces import PerturbationStrategy


def _encode(image_rgb: Any, fmt: str, **options: Any) -> bytes:
    """Simpan array RGB ke memori (bukan ke disk) dan kembalikan isi berkasnya."""
    from PIL import Image

    buffer = io.BytesIO()
    Image.fromarray(image_rgb).save(buffer, format=fmt, **options)
    return buffer.getvalue()


class ResolutionStrategy:
    """Parameter 1: perkecil ke ``target_px``, simpan PNG, lalu perbesar lagi ke acuan."""

    parameter_name = "resolution_px"

    def __init__(self, target_px: int, ref_size: tuple[int, int] = (224, 224)) -> None:
        self._px = target_px
        self._ref = ref_size
        self.level_label = f"{target_px} px"
        self.stored_pixels = target_px * target_px

    def apply(self, image_rgb: Any) -> tuple[Any, int]:
        import numpy as np
        from PIL import Image

        small = Image.fromarray(image_rgb).resize((self._px, self._px), Image.Resampling.BICUBIC)
        size_bytes = len(_encode(np.asarray(small), "PNG", optimize=True))
        # PSNR/SSIM hanya sah kalau ukuran kedua citra sama, jadi dikembalikan ke 224 px.
        aligned = small.resize(self._ref, Image.Resampling.BICUBIC)
        return np.asarray(aligned, dtype=np.uint8), size_bytes


class JpegQualityStrategy:
    """Parameter 2: kompresi JPEG. Kualitas rendah memunculkan kotak 8x8 (blocking)."""

    parameter_name = "jpeg_quality"

    def __init__(self, quality: int) -> None:
        self._q = quality
        self.level_label = f"Q={quality}"

    def apply(self, image_rgb: Any) -> tuple[Any, int]:
        import numpy as np
        from PIL import Image

        data = _encode(image_rgb, "JPEG", quality=self._q)
        with Image.open(io.BytesIO(data)) as decoded:
            return np.asarray(decoded.convert("RGB"), dtype=np.uint8), len(data)


class BitDepthStrategy:
    """Parameter 3: kurangi jumlah level warna per kanal. Level sedikit memunculkan banding."""

    parameter_name = "bit_depth"

    def __init__(self, bits: int) -> None:
        self._levels = 2**bits
        self.level_label = f"{self._levels} level"

    def apply(self, image_rgb: Any) -> tuple[Any, int]:
        import numpy as np

        # Level dibagi rata dari 0 sampai 255 lalu tiap piksel dibulatkan ke level terdekat.
        # Cara potong bit (x >> n) << n selalu membulatkan ke bawah, sehingga citra ikut
        # menggelap dan PSNR turun karena kecerahan, bukan karena banding.
        step = 255.0 / (self._levels - 1)
        quantized = np.rint(np.rint(image_rgb / step) * step).astype(np.uint8)
        return quantized, len(_encode(quantized, "PNG", optimize=True))


def blocking_index(image_rgb: Any) -> float:
    """Lompatan kecerahan di batas blok 8x8 dibagi lompatan di tempat lain (1,0 = tidak ada blok)."""
    import numpy as np

    gray = image_rgb.astype(np.float64).mean(axis=2)
    jump = np.abs(np.diff(gray, axis=1))  # kolom ke-i = selisih piksel i dan i+1
    is_border = np.arange(1, gray.shape[1]) % 8 == 0
    return float((jump[:, is_border].mean() + 1e-3) / (jump[:, ~is_border].mean() + 1e-3))


def mean_unique_levels(region_rgb: Any) -> float:
    """Rata-rata jumlah nilai warna berbeda per kanal. Makin sedikit, makin kasar gradasinya."""
    import numpy as np

    return float(np.mean([np.unique(region_rgb[..., c]).size for c in range(3)]))


def pick_rows(
    rows: Sequence[dict[str, str]], eval_split: str, max_per_session: int | None, seed: int
) -> list[dict[str, str]]:
    """Ambil baris manifest sesuai split ("all" = semua), maksimal N foto per sesi."""
    sessions: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        if eval_split in ("all", row["split"]):
            sessions[(row["city"], row["datetime_iso"])].append(row)

    rng = random.Random(seed)
    picked: list[dict[str, str]] = []
    for key in sorted(sessions):
        group = sessions[key]
        if max_per_session and len(group) > max_per_session:
            group = rng.sample(group, max_per_session)
        picked.extend(group)
    return picked


class OFATExperimentRunner:
    """Menjalankan 9 konfigurasi OFAT dan menyimpan tabel serta gambar Bagian C."""

    def __init__(
        self, config: ProjectConfig, strategies: Sequence[PerturbationStrategy] | None = None
    ) -> None:
        self._cfg = config
        exp = config.experiments
        self._strategies: list[PerturbationStrategy] = (
            list(strategies)
            if strategies is not None
            else [
                *[ResolutionStrategy(px, exp.reference_size) for px in exp.resolutions_px],
                *[JpegQualityStrategy(q) for q in exp.jpeg_qualities],
                *[BitDepthStrategy(b) for b in exp.bit_depths],
            ]
        )

    # ------------------------------------------------------------------ alur utama
    def run(self) -> Path:
        """Jalankan semua konfigurasi, simpan ``exp_3x3_results.csv`` dan empat gambar."""
        import pandas as pd

        exp = self._cfg.experiments
        manifest = pd.read_csv(self._cfg.paths.manifest_csv, dtype=str, keep_default_na=False)
        rows = pick_rows(
            manifest.to_dict("records"),
            exp.eval_split,
            getattr(exp, "eval_max_per_session", None),
            self._cfg.random_seed,
        )
        if not rows:
            raise ValueError(f"Tidak ada foto untuk eval_split='{exp.eval_split}'.")

        measurements = []
        for row in rows:
            reference = self._load_reference(row)
            for strategy in self._strategies:
                measurements.append(self._measure(row, reference, strategy))

        summary = self._summarise(pd.DataFrame(measurements))
        out_csv = self._cfg.paths.tables_dir / "exp_3x3_results.csv"
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        summary.to_csv(out_csv, index=False)

        self._cfg.paths.figures_dir.mkdir(parents=True, exist_ok=True)
        self._save_tradeoff(summary)
        self._save_artifact_panels(rows)
        return out_csv

    def _load_reference(self, row: dict[str, str]) -> Any:
        """Baca foto asli, luruskan EXIF, paksa RGB, dan pastikan ukurannya = acuan."""
        import numpy as np
        from PIL import Image, ImageOps

        with Image.open(self._cfg.root_dir / row["rel_path"]) as im:
            rgb = ImageOps.exif_transpose(im).convert("RGB")
        if rgb.size != self._cfg.experiments.reference_size:
            rgb = rgb.resize(self._cfg.experiments.reference_size, Image.Resampling.BICUBIC)
        return np.asarray(rgb, dtype=np.uint8)

    def _sky_crop(self, image_rgb: Any) -> Any:
        """Potong area langit sesuai ``crop_box_ratio`` di config.yaml."""
        height, width = image_rgb.shape[:2]
        x0, y0, x1, y1 = self._cfg.experiments.crop_box_ratio
        return image_rgb[int(height * y0) : int(height * y1), int(width * x0) : int(width * x1)]

    # ------------------------------------------------------------------ pengukuran
    def _measure(
        self, row: dict[str, str], reference: Any, strategy: PerturbationStrategy
    ) -> dict[str, Any]:
        """Ukur satu foto pada satu konfigurasi."""
        import numpy as np
        from skimage.metrics import peak_signal_noise_ratio, structural_similarity

        start = time.perf_counter()
        degraded, size_bytes = strategy.apply(reference)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        assert_aligned_image_dimensions(reference.shape, degraded.shape)

        identical = np.array_equal(reference, degraded)
        return {
            "parameter": strategy.parameter_name,
            "level": strategy.level_label,
            "session": f"{row['city']}|{row['datetime_iso']}",
            "size_bytes": size_bytes,
            # bpp dihitung terhadap piksel yang benar-benar disimpan (64 px = 4.096 piksel).
            "bpp": size_bytes * 8.0 / getattr(strategy, "stored_pixels", reference[..., 0].size),
            "time_ms": elapsed_ms,
            # PSNR citra identik = tak hingga, jadi dikosongkan dan ditulis "Inf" di ringkasan.
            "psnr_db": np.nan
            if identical
            else peak_signal_noise_ratio(reference, degraded, data_range=255),
            "ssim": 1.0
            if identical
            else structural_similarity(reference, degraded, channel_axis=-1, data_range=255),
            "blocking_index": blocking_index(degraded),
            "sky_levels": mean_unique_levels(self._sky_crop(degraded)),
        }

    def _summarise(self, measurements: Any) -> Any:
        """Rata-rata per sesi, lalu mean dan standar deviasi antar sesi."""
        import pandas as pd

        width, height = self._cfg.experiments.reference_size
        raw_bytes = width * height * 3
        metrics = ["size_bytes", "bpp", "time_ms", "psnr_db", "ssim", "blocking_index", "sky_levels"]

        results = []
        for (parameter, level), part in measurements.groupby(["parameter", "level"], sort=False):
            per_session = part.groupby("session")[metrics].mean()
            mean, std = per_session.mean(), per_session.std(ddof=1)
            results.append(
                {
                    "parameter": parameter,
                    "level": level,
                    "n_images": len(part),
                    "n_sessions": len(per_session),
                    "avg_size_kb": round(mean["size_bytes"] / 1000, 2),
                    "total_size_mb": round(part["size_bytes"].sum() / 1e6, 2),
                    "compression_ratio": round(raw_bytes / mean["size_bytes"], 2),
                    "bpp": round(mean["bpp"], 3),
                    "avg_time_ms": round(mean["time_ms"], 2),
                    "psnr_mean_db": "Inf" if pd.isna(mean["psnr_db"]) else round(mean["psnr_db"], 2),
                    "psnr_std_db": "" if pd.isna(mean["psnr_db"]) else round(std["psnr_db"], 2),
                    "ssim_mean": round(mean["ssim"], 4),
                    "ssim_std": round(std["ssim"], 4),
                    "blocking_index": round(mean["blocking_index"], 3),
                    "sky_levels": round(mean["sky_levels"], 1),
                }
            )
        return pd.DataFrame(results)

    # ------------------------------------------------------------------ gambar
    def _save_tradeoff(self, summary: Any) -> None:
        """Grafik ukuran berkas terhadap PSNR dan SSIM (dua panel, satu sumbu y masing-masing)."""
        import matplotlib.pyplot as plt
        import pandas as pd

        styles = {
            "resolution_px": ("Resolusi", "#257de0", "o"),
            "jpeg_quality": ("Kualitas JPEG", "#f47230", "s"),
            "bit_depth": ("Level warna", "#00b894", "^"),
        }
        data = summary.assign(psnr=pd.to_numeric(summary["psnr_mean_db"], errors="coerce"))
        data.loc[data["psnr_mean_db"] == "Inf", "psnr"] = float("nan")

        fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
        for ax, column, title in (
            (axes[0], "psnr", "PSNR (dB), makin tinggi makin mirip asli"),
            (axes[1], "ssim_mean", "SSIM, makin dekat 1 makin mirip asli"),
        ):
            for parameter, (label, color, marker) in styles.items():
                part = data[(data["parameter"] == parameter) & data[column].notna()]
                ax.plot(
                    part["avg_size_kb"], part[column], color=color, marker=marker,
                    linewidth=2, markersize=8, label=label,
                )  # fmt: skip
                for _, point in part.iterrows():
                    # 224 px dan 256 level adalah titik acuan yang sama, jadi cukup satu label.
                    is_reference = point["psnr_mean_db"] == "Inf"
                    if is_reference and parameter != "resolution_px":
                        continue
                    # Label kualitas JPEG ditaruh di kiri atas supaya tidak tertimpa garis.
                    left = parameter == "jpeg_quality"
                    ax.annotate(
                        "acuan" if is_reference else point["level"],
                        (point["avg_size_kb"], point[column]),
                        xytext=(-6, 5) if left else (6, -12), ha="right" if left else "left",
                        textcoords="offset points", fontsize=8, color="#333333",
                    )  # fmt: skip
            ax.set_xlabel("Ukuran rata-rata per foto (KB)")
            ax.set_title(title, fontsize=10, loc="left")
            ax.grid(color="#e5e5e5", linewidth=0.8)
            ax.margins(x=0.14, y=0.12)
            ax.spines[["top", "right"]].set_visible(False)
        axes[0].legend(frameon=False, fontsize=9)
        fig.tight_layout()
        fig.savefig(self._cfg.paths.figures_dir / "exp_3x3_tradeoff.png", dpi=300)
        plt.close(fig)

    def _pick_artifact_samples(self, rows: Sequence[dict[str, str]]) -> list[tuple[str, Any]]:
        """Pilih satu foto udara baik dan satu foto udara buruk yang langitnya paling mulus."""
        import numpy as np

        chosen: list[tuple[str, Any]] = []
        for title, classes in (("Good", {"Good"}), ("Unhealthy/Severe", {"Unhealthy", "Severe"})):
            best: tuple[float, Any] | None = None
            for row in rows:
                if row["aqi_class_4"] not in classes:
                    continue
                image = self._load_reference(row)
                gray = self._sky_crop(image).astype(np.float64).mean(axis=2)
                # Banding baru terlihat kalau ada gradasi, jadi langit yang rata total dilewati.
                if np.percentile(gray, 98) - np.percentile(gray, 2) < 15:
                    continue
                roughness = float(np.abs(np.diff(gray, axis=0)).mean())
                if best is None or roughness < best[0]:
                    best = (roughness, image)
            if best is not None:
                chosen.append((title, best[1]))
        return chosen

    def _save_artifact_panels(self, rows: Sequence[dict[str, str]]) -> None:
        """Satu gambar per parameter: kolom = level, baris = foto utuh dan perbesaran langit."""
        import matplotlib.pyplot as plt
        import numpy as np
        from matplotlib.patches import Rectangle

        samples = self._pick_artifact_samples(rows)
        if not samples:
            return

        names = {
            "resolution_px": "artifact_resolution.png",
            "jpeg_quality": "artifact_blocking.png",
            "bit_depth": "artifact_banding.png",
        }
        for parameter, filename in names.items():
            group = [s for s in self._strategies if s.parameter_name == parameter]
            if not group:
                continue
            # Banding dan blocking terlihat di langit. Hilangnya detail karena resolusi
            # terlihat di tepi gedung dan pohon, jadi yang diperbesar bagian cakrawala.
            is_resolution = parameter == "resolution_px"
            x0, y0, x1, y1 = (
                (0.1, 0.6, 0.9, 1.0) if is_resolution else self._cfg.experiments.crop_box_ratio
            )
            fig, axes = plt.subplots(
                2 * len(samples), len(group),
                figsize=(3.4 * len(group), 5.6 * len(samples)), squeeze=False,
            )  # fmt: skip
            for s_idx, (title, image) in enumerate(samples):
                # Rentang kontras diambil dari foto asli dan dipakai sama untuk semua kolom.
                low, high = (
                    (0.0, 255.0)
                    if is_resolution
                    else np.percentile(self._sky_crop(image), [1, 99])
                )
                for col, strategy in enumerate(group):
                    degraded, _ = strategy.apply(image)
                    height, width = degraded.shape[:2]
                    top, bottom = axes[2 * s_idx, col], axes[2 * s_idx + 1, col]

                    top.imshow(degraded)
                    top.add_patch(
                        Rectangle(
                            (width * x0, height * y0), width * (x1 - x0), height * (y1 - y0),
                            fill=False, edgecolor="#dc3c3d", linewidth=1.5,
                        )
                    )  # fmt: skip
                    top.set_title(f"{title}: {strategy.level_label}", fontsize=10)

                    crop = degraded[
                        int(height * y0) : int(height * y1), int(width * x0) : int(width * x1)
                    ].astype(np.float64)
                    stretched = np.clip((crop - low) / max(high - low, 1.0), 0, 1)
                    bottom.imshow(stretched, interpolation="nearest")
                    note = "cakrawala diperbesar" if is_resolution else "kontras diperkuat"
                    bottom.set_title(f"Area kotak, {note}", fontsize=9)
                    top.axis("off")
                    bottom.axis("off")
            fig.tight_layout()
            fig.savefig(self._cfg.paths.figures_dir / filename, dpi=300)
            plt.close(fig)
