"""Bagian C Kommul: Eksperimen 3x3 OFAT, PSNR/SSIM sejajar & bukti artefak (PIC: Arif).

Menggunakan Strategy Pattern (OCP + LSP + DIP): menambah variasi eksperimen baru cukup
menambah kelas yang memenuhi ``PerturbationStrategy`` tanpa mengubah ``OFATExperimentRunner``.
"""

from __future__ import annotations

import csv
import io
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from sky_aqi.config import ProjectConfig
from sky_aqi.guardrails import assert_aligned_image_dimensions
from sky_aqi.interfaces import PerturbationStrategy


class ResolutionStrategy:
    """OFAT Parameter 1: Downsample resolusi spasial lalu upscale sejajar ke ukuran referensi."""

    def __init__(self, target_px: int, ref_size: tuple[int, int] = (224, 224)) -> None:
        self._px = target_px
        self._ref = ref_size

    @property
    def parameter_name(self) -> str:
        return "resolution_px"

    @property
    def level_label(self) -> str:
        return f"{self._px}x{self._px}"

    def apply(self, image_rgb: Any) -> tuple[Any, int]:
        import numpy as np
        from PIL import Image

        pil_img = Image.fromarray(image_rgb)
        down = pil_img.resize((self._px, self._px), resample=Image.Resampling.BICUBIC)
        buf = io.BytesIO()
        down.save(buf, format="PNG", optimize=True)
        encoded_bytes = len(buf.getvalue())

        aligned = down.resize(self._ref, resample=Image.Resampling.BICUBIC)
        return np.asarray(aligned, dtype=np.uint8), encoded_bytes


class JpegQualityStrategy:
    """OFAT Parameter 2: Kompresi lossy JPEG (Q=90, 60, 30) untuk menguji artefak blocking 8x8."""

    def __init__(self, quality: int) -> None:
        self._q = quality

    @property
    def parameter_name(self) -> str:
        return "jpeg_quality"

    @property
    def level_label(self) -> str:
        return f"Q={self._q}"

    def apply(self, image_rgb: Any) -> tuple[Any, int]:
        import numpy as np
        from PIL import Image

        buf = io.BytesIO()
        Image.fromarray(image_rgb).save(buf, format="JPEG", quality=self._q)
        raw = buf.getvalue()
        with Image.open(io.BytesIO(raw)) as dec:
            arr = np.asarray(dec.convert("RGB"), dtype=np.uint8)
        return arr, len(raw)


class BitDepthStrategy:
    """OFAT Parameter 3: Kuantisasi warna seragam (8-bit, 4-bit, 2-bit) untuk bukti banding."""

    def __init__(self, bits: int) -> None:
        self._bits = bits

    @property
    def parameter_name(self) -> str:
        return "bit_depth"

    @property
    def level_label(self) -> str:
        return f"{self._bits}-bit ({2 ** self._bits} lv)"

    def apply(self, image_rgb: Any) -> tuple[Any, int]:
        import numpy as np
        from PIL import Image

        if self._bits >= 8:
            quant = image_rgb.copy()
        else:
            shift = 8 - self._bits
            quant = ((image_rgb >> shift) << shift).astype(np.uint8)

        buf = io.BytesIO()
        Image.fromarray(quant).save(buf, format="PNG", optimize=True)
        return quant, len(buf.getvalue())


class OFATExperimentRunner:
    """Menjalankan matriks 3x3 OFAT dengan penyelarasan PSNR/SSIM ketat & simpan panel artefak."""

    def __init__(
        self, config: ProjectConfig, strategies: Sequence[PerturbationStrategy] | None = None
    ) -> None:
        self._cfg = config
        ref_size = config.experiments.reference_size
        self._strategies: list[PerturbationStrategy] = (
            list(strategies)
            if strategies is not None
            else [
                *[ResolutionStrategy(px, ref_size=ref_size) for px in config.experiments.resolutions_px],
                *[JpegQualityStrategy(q) for q in config.experiments.jpeg_qualities],
                *[BitDepthStrategy(b) for b in config.experiments.bit_depths],
            ]
        )

    def run(self) -> Path:
        """Evaluasi semua strategi pada split uji, simpan CSV hasil & panel visual artefak."""
        import numpy as np
        from PIL import Image, ImageOps
        from skimage.metrics import peak_signal_noise_ratio, structural_similarity

        manifest = self._cfg.paths.manifest_csv
        if not manifest.exists():
            raise FileNotFoundError(f"Manifest tidak ditemukan: {manifest}")

        eval_split = self._cfg.experiments.eval_split
        ref_size = self._cfg.experiments.reference_size

        with manifest.open("r", encoding="utf-8") as handle:
            rows = [r for r in csv.DictReader(handle) if r["split"] == eval_split]

        refs: list[tuple[str, Any]] = []
        for r in rows:
            with Image.open(self._cfg.root_dir / r["rel_path"]) as im:
                rgb = ImageOps.exif_transpose(im).convert("RGB").resize(
                    ref_size, resample=Image.Resampling.BICUBIC
                )
                refs.append((r["image_id"], np.asarray(rgb, dtype=np.uint8)))

        results: list[dict[str, Any]] = []
        raw_ref_bytes = ref_size[0] * ref_size[1] * 3

        for strat in self._strategies:
            sizes, times_ms, psnrs, ssims = [], [], [], []
            for _, ref_arr in refs:
                t0 = time.perf_counter()
                deg_arr, enc_bytes = strat.apply(ref_arr)
                times_ms.append((time.perf_counter() - t0) * 1000.0)
                sizes.append(enc_bytes)

                # Guardrail WAJIB: dimensi harus sejajar persis sebelum PSNR/SSIM dihitung
                assert_aligned_image_dimensions(ref_arr.shape, deg_arr.shape)
                if np.array_equal(ref_arr, deg_arr):
                    psnrs.append(float("inf"))
                    ssims.append(1.0)
                else:
                    psnrs.append(float(peak_signal_noise_ratio(ref_arr, deg_arr, data_range=255)))
                    ssims.append(
                        float(structural_similarity(ref_arr, deg_arr, channel_axis=-1, data_range=255))
                    )

            avg_bytes = float(np.mean(sizes))
            finite_p = [v for v in psnrs if np.isfinite(v)]
            psnr_mean = "Inf" if not finite_p else f"{np.mean(finite_p):.2f} +/- {np.std(finite_p):.2f}"
            results.append(
                {
                    "parameter": strat.parameter_name,
                    "level": strat.level_label,
                    "eval_split": eval_split,
                    "n_images": len(refs),
                    "avg_size_kb": round(avg_bytes / 1024.0, 2),
                    "compression_ratio": round(raw_ref_bytes / max(avg_bytes, 1.0), 2),
                    "bpp": round((avg_bytes * 8.0) / (ref_size[0] * ref_size[1]), 3),
                    "avg_time_ms": round(float(np.mean(times_ms)), 3),
                    "psnr_db": psnr_mean,
                    "ssim_mean": round(float(np.mean(ssims)), 4),
                    "ssim_std": round(float(np.std(ssims)), 4),
                }
            )

        out_csv = self._cfg.paths.tables_dir / "exp_3x3_results.csv"
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        with out_csv.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(results[0].keys()))
            writer.writeheader()
            writer.writerows(results)

        if refs:
            self._save_artifact_panels(refs[0][1])

        return out_csv

    def _save_artifact_panels(self, sample_rgb: Any) -> None:
        """Bangun panel perbandingan visual artefak banding (4/2-bit) dan blocking (JPEG Q30)."""
        import matplotlib.pyplot as plt

        h, w, _ = sample_rgb.shape
        x0, y0, x1, y1 = self._cfg.experiments.crop_box_ratio
        cx0, cy0, cx1, cy1 = int(w * x0), int(h * y0), int(w * x1), int(h * y1)

        banding_4, _ = BitDepthStrategy(4).apply(sample_rgb)
        banding_2, _ = BitDepthStrategy(2).apply(sample_rgb)
        blocking_30, _ = JpegQualityStrategy(30).apply(sample_rgb)
        res_64, _ = ResolutionStrategy(64, self._cfg.experiments.reference_size).apply(sample_rgb)

        panels = [
            (
                "artifact_banding.png",
                [("Referensi 8-bit", sample_rgb), ("Kuantisasi 4-bit", banding_4), ("Kuantisasi 2-bit (Banding)", banding_2)],
            ),
            (
                "artifact_blocking.png",
                [("Referensi PNG", sample_rgb), ("JPEG Q=30 (Blocking 8x8)", blocking_30), ("Resolusi 64px (Blur)", res_64)],
            ),
        ]

        fig_dir = self._cfg.paths.figures_dir
        fig_dir.mkdir(parents=True, exist_ok=True)

        for fname, items in panels:
            fig, axes = plt.subplots(2, len(items), figsize=(10.5, 6.2), dpi=300)
            for idx, (title, arr) in enumerate(items):
                axes[0, idx].imshow(arr)
                axes[0, idx].set_title(title, fontsize=10, fontweight="bold")
                axes[0, idx].axis("off")

                axes[1, idx].imshow(arr[cy0:cy1, cx0:cx1])
                axes[1, idx].set_title("Zoom Area Langit", fontsize=9)
                axes[1, idx].axis("off")

            plt.tight_layout()
            fig.savefig(fig_dir / fname, dpi=300, bbox_inches="tight")
            plt.close(fig)
