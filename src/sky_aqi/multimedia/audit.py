"""Bagian A Kommul: Audit metadata Pillow & perhitungan teknis citra (PIC: Razqa)."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sky_aqi.config import ProjectConfig


@dataclass(frozen=True)
class TechnicalImageMetrics:
    """Rumus teknis wajib Bagian A Komputasi Multimedia."""

    width: int
    height: int
    channels: int
    raw_bytes: int
    encoded_bytes: int
    compression_ratio: float
    savings_pct: float
    bpp_after_compression: float
    print_width_in_300dpi: float
    print_height_in_300dpi: float
    print_width_cm_300dpi: float
    print_height_cm_300dpi: float


def compute_technical_metrics(
    width: int, height: int, encoded_bytes: int, channels: int = 3, dpi: int = 300
) -> TechnicalImageMetrics:
    """Hitung ukuran raw, rasio kompresi, bpp, dan ukuran cetak 300 DPI secara eksak."""
    raw_bytes = width * height * channels
    ratio = raw_bytes / max(encoded_bytes, 1)
    savings_pct = (1.0 - (encoded_bytes / max(raw_bytes, 1))) * 100.0
    bpp = (encoded_bytes * 8.0) / max(width * height, 1)
    w_in = width / float(dpi)
    h_in = height / float(dpi)
    return TechnicalImageMetrics(
        width=width,
        height=height,
        channels=channels,
        raw_bytes=raw_bytes,
        encoded_bytes=encoded_bytes,
        compression_ratio=ratio,
        savings_pct=savings_pct,
        bpp_after_compression=bpp,
        print_width_in_300dpi=w_in,
        print_height_in_300dpi=h_in,
        print_width_cm_300dpi=w_in * 2.54,
        print_height_cm_300dpi=h_in * 2.54,
    )


class PillowMetadataAuditor:
    """Mengaudit metadata aktual seluruh citra pada ``dataset_manifest.csv``."""

    def __init__(self, config: ProjectConfig) -> None:
        self._cfg = config

    def run(self) -> Path:
        """Audit semua citra di manifest dan simpan ``outputs/tables/metadata_audit.csv``."""
        from PIL import Image

        manifest = self._cfg.paths.manifest_csv
        if not manifest.exists():
            raise FileNotFoundError(
                f"Manifest belum ada: {manifest}. Jalankan `curate` terlebih dahulu."
            )

        rows_out: list[dict[str, Any]] = []
        with manifest.open("r", encoding="utf-8") as handle:
            for item in csv.DictReader(handle):
                img_path = self._cfg.root_dir / item["rel_path"]
                file_bytes = img_path.stat().st_size
                with Image.open(img_path) as im:
                    w, h = im.size
                    mode = im.mode
                    fmt = im.format or img_path.suffix.lstrip(".").upper()
                    exif = im.getexif()
                    has_exif = bool(exif and len(exif) > 0)
                    dpi_info = im.info.get("dpi", "")

                channels = 3 if mode == "RGB" else (4 if mode == "RGBA" else 1)
                m = compute_technical_metrics(w, h, file_bytes, channels=channels)
                rows_out.append(
                    {
                        "image_id": item["image_id"],
                        "aqi_class_4": item["aqi_class_4"],
                        "format": fmt,
                        "mode": mode,
                        "width": w,
                        "height": h,
                        "has_exif": has_exif,
                        "dpi_meta": str(dpi_info),
                        "raw_bytes": m.raw_bytes,
                        "encoded_bytes": m.encoded_bytes,
                        "compression_ratio": round(m.compression_ratio, 3),
                        "savings_pct": round(m.savings_pct, 2),
                        "bpp_after_compression": round(m.bpp_after_compression, 3),
                        "print_cm_300dpi": f"{m.print_width_cm_300dpi:.2f} x {m.print_height_cm_300dpi:.2f}",
                    }
                )

        out_path = self._cfg.paths.tables_dir / "metadata_audit.csv"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows_out[0].keys()))
            writer.writeheader()
            writer.writerows(rows_out)
        return out_path
