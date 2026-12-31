"""Bagian A.4 Kommul: Benchmark perbandingan 3 format (PNG, JPEG, WebP) (PIC: Pradana)."""

from __future__ import annotations

import csv
import io
import time
from pathlib import Path
from typing import Any

from sky_aqi.config import ProjectConfig
from sky_aqi.guardrails import assert_aligned_image_dimensions


class ImageFormatBenchmarker:
    """Membandingkan PNG, JPEG, dan WebP pada 4 aspek: ukuran, PSNR/SSIM, kecepatan, kompatibilitas."""

    COMPATIBILITY_NOTES = {
        "PNG_lossless": "Universal (Pillow, OpenCV, browser, alat riset); ideal untuk arsip/training",
        "JPEG_Q85": "Universal lintas perangkat & kamera; lossy 8x8 DCT",
        "JPEG_Q60": "Universal; mulai tampak penurunan ketajaman langit halus",
        "WebP_lossless": "Modern (Pillow, OpenCV, browser modern); dukungan software lama lebih terbatas",
        "WebP_Q80": "Modern (web/dashboard efisien); dukungan aplikasi desktop lawas terbatas",
    }

    def __init__(self, config: ProjectConfig) -> None:
        self._cfg = config

    def run(self) -> Path:
        """Uji format simpan pada sampel manifest dan ekspor ``outputs/tables/format_comparison.csv``."""
        import numpy as np
        from PIL import Image, ImageOps
        from skimage.metrics import peak_signal_noise_ratio, structural_similarity

        manifest = self._cfg.paths.manifest_csv
        if not manifest.exists():
            raise FileNotFoundError(f"Manifest tidak ditemukan: {manifest}")

        with manifest.open("r", encoding="utf-8") as handle:
            all_rows = list(csv.DictReader(handle))

        # Sampling merata lintas sesi unik (kota + waktu) agar tidak bias ke 1 kelas saja
        # (sebelumnya 500 baris pertama manifest seluruhnya kelas Good).
        items = self._sample_balanced_across_sessions(
            all_rows,
            limit=self._cfg.format_benchmark.sample_limit,
            seed=self._cfg.random_seed,
        )

        specs: list[tuple[str, str, dict[str, Any]]] = [("PNG_lossless", "PNG", {"optimize": True})]
        for q in self._cfg.format_benchmark.jpeg_qualities:
            specs.append((f"JPEG_Q{q}", "JPEG", {"quality": q}))
        specs.append(("WebP_lossless", "WEBP", {"lossless": True}))
        for q in self._cfg.format_benchmark.webp_qualities:
            specs.append((f"WebP_Q{q}", "WEBP", {"quality": q}))

        summary_rows: list[dict[str, Any]] = []
        loaded_images: list[tuple[Image.Image, Any]] = []
        for item in items:
            with Image.open(self._cfg.root_dir / item["rel_path"]) as im:
                rgb = ImageOps.exif_transpose(im).convert("RGB")
                loaded_images.append((rgb.copy(), np.asarray(rgb, dtype=np.uint8)))

        for label, fmt, save_kwargs in specs:
            sizes: list[int] = []
            enc_ms: list[float] = []
            dec_ms: list[float] = []
            psnrs: list[float] = []
            ssims: list[float] = []

            for pil_img, ref_arr in loaded_images:
                buf = io.BytesIO()
                t0 = time.perf_counter()
                pil_img.save(buf, format=fmt, **save_kwargs)
                enc_ms.append((time.perf_counter() - t0) * 1000.0)
                raw_bytes = buf.getvalue()
                sizes.append(len(raw_bytes))

                t1 = time.perf_counter()
                with Image.open(io.BytesIO(raw_bytes)) as dec_im:
                    dec_arr = np.asarray(dec_im.convert("RGB"), dtype=np.uint8)
                dec_ms.append((time.perf_counter() - t1) * 1000.0)

                assert_aligned_image_dimensions(ref_arr.shape, dec_arr.shape)
                if np.array_equal(ref_arr, dec_arr):
                    psnrs.append(float("inf"))
                    ssims.append(1.0)
                else:
                    psnrs.append(float(peak_signal_noise_ratio(ref_arr, dec_arr, data_range=255)))
                    ssims.append(
                        float(structural_similarity(ref_arr, dec_arr, channel_axis=-1, data_range=255))
                    )

            finite_psnr = [v for v in psnrs if np.isfinite(v)]
            psnr_str = "Inf (Lossless)" if not finite_psnr else f"{np.mean(finite_psnr):.2f}"
            summary_rows.append(
                {
                    "format_config": label,
                    "sample_count": len(loaded_images),
                    "avg_size_kb": round(float(np.mean(sizes)) / 1024.0, 2),
                    "total_size_mb": round(float(np.sum(sizes)) / (1024.0 * 1024.0), 3),
                    "mean_psnr_db": psnr_str,
                    "mean_ssim": round(float(np.mean(ssims)), 4),
                    "avg_encode_ms": round(float(np.mean(enc_ms)), 3),
                    "avg_decode_ms": round(float(np.mean(dec_ms)), 3),
                    "compatibility": self.COMPATIBILITY_NOTES.get(label, "Standard"),
                }
            )

        out_path = self._cfg.paths.tables_dir / "format_comparison.csv"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(summary_rows[0].keys()))
            writer.writeheader()
            writer.writerows(summary_rows)
        return out_path

    @staticmethod
    def _sample_balanced_across_sessions(
        rows: list[dict[str, Any]], limit: int, seed: int
    ) -> list[dict[str, Any]]:
        """Ambil hingga ``limit`` citra secara merata dari seluruh sesi unik ``(city, datetime_iso)``."""
        import random
        from collections import defaultdict

        rng = random.Random(seed)
        by_session: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            skey = f"{r.get('city', '')}|{r.get('datetime_iso', '')}" or r["image_id"]
            by_session[skey].append(r)

        session_keys = sorted(by_session.keys())
        for skey in session_keys:
            rng.shuffle(by_session[skey])

        selected: list[dict[str, Any]] = []
        round_idx = 0
        while len(selected) < limit:
            added_this_round = False
            for skey in session_keys:
                bucket = by_session[skey]
                if round_idx < len(bucket):
                    selected.append(bucket[round_idx])
                    added_this_round = True
                    if len(selected) >= limit:
                        break
            if not added_this_round:
                break
            round_idx += 1
        return selected
