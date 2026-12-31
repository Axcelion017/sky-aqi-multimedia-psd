"""Curator for Kaggle AQI dataset (full 12,240 or balanced subset) & ``dataset_manifest.csv`` (SRP)."""

from __future__ import annotations

import csv
import random
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Any

from sky_aqi.config import ProjectConfig
from sky_aqi.data.splitter import StratifiedAntiLeakageSplitter
from sky_aqi.guardrails import enforce_determinism

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


class KaggleAQICurator:
    """Mengkurasi seluruh 12.240 citra valid (atau subset seimbang) beserta manifest & split."""

    def __init__(self, config: ProjectConfig) -> None:
        self._cfg = config
        self._splitter = StratifiedAntiLeakageSplitter(config.split, seed=config.random_seed)

    def curate(self, source_dir: Path, metadata_csv: Path | None = None) -> Path:
        """Salin citra valid ke ``raw_dir`` dan tulis ``dataset_manifest.csv`` lengkap (6 & 4 kelas)."""
        from PIL import Image

        enforce_determinism(self._cfg.random_seed)
        source_dir = Path(source_dir).resolve()
        if not source_dir.exists():
            raise FileNotFoundError(f"Folder sumber Kaggle tidak ditemukan: {source_dir}")

        sensor_lookup = self._load_optional_sensor_csv(metadata_csv or self._find_sensor_csv(source_dir))
        candidates_by_class: dict[str, list[Path]] = defaultdict(list)

        for img_path in sorted(source_dir.rglob("*")):
            if not img_path.is_file() or img_path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue
            mapped_cls = self._infer_target_class(img_path)
            if mapped_cls is None:
                continue
            # Validasi cepat bisa dibuka Pillow tanpa corrupt
            try:
                with Image.open(img_path) as im:
                    im.verify()
            except Exception:
                continue
            candidates_by_class[mapped_cls].append(img_path)

        rng = random.Random(self._cfg.random_seed)
        raw_out = self._cfg.paths.raw_dir
        raw_out.mkdir(parents=True, exist_ok=True)

        rows: list[dict[str, Any]] = []
        use_full = self._cfg.dataset.use_full_dataset or self._cfg.dataset.samples_per_class <= 0
        per_class = self._cfg.dataset.samples_per_class

        for cls_name in self._cfg.dataset.target_classes_4:
            pool = candidates_by_class.get(cls_name, [])
            if use_full:
                selected = pool
            else:
                if len(pool) < per_class:
                    raise ValueError(
                        f"Kelas '{cls_name}' hanya memiliki {len(pool)} citra valid, "
                        f"dibutuhkan minimal {per_class} citra."
                    )
                selected = rng.sample(pool, per_class)

            cls_dir = raw_out / cls_name
            cls_dir.mkdir(parents=True, exist_ok=True)

            for idx, src_path in enumerate(selected, start=1):
                image_id = f"{cls_name.lower()}_{idx:05d}"
                dst_name = f"{image_id}{src_path.suffix.lower()}"
                dst_path = cls_dir / dst_name
                if not dst_path.exists():
                    shutil.copy2(src_path, dst_path)

                sensor = sensor_lookup.get(src_path.name, {})
                city = str(sensor.get("Location") or sensor.get("City") or self._infer_city(src_path)).strip()
                dt_iso = self._parse_datetime_iso(sensor)
                group_key = f"{city}_{dt_iso[:13]}" if dt_iso else image_id
                day_key = f"{city}_{dt_iso[:10]}" if dt_iso else image_id
                cls_6 = str(sensor.get("AQI_Class") or src_path.parent.name).strip()

                rows.append(
                    {
                        "image_id": image_id,
                        "original_filename": src_path.name,
                        "rel_path": str(dst_path.relative_to(self._cfg.root_dir)),
                        "city": city,
                        "datetime_iso": dt_iso,
                        "location_hour_group": group_key,
                        "location_day_group": day_key,
                        "pm25_ugm3": sensor.get("PM2.5", ""),
                        "pm10_ugm3": sensor.get("PM10", ""),
                        "so2_ugm3": sensor.get("SO2", ""),
                        "co_ugm3": sensor.get("CO", ""),
                        "o3_ugm3": sensor.get("O3", ""),
                        "no2_ugm3": sensor.get("NO2", ""),
                        "aqi_orig": sensor.get("AQI", ""),
                        "aqi_class_6": cls_6,
                        "aqi_class_4": cls_name,
                    }
                )

        rows_with_splits = self._splitter.assign_splits(rows)
        manifest_path = self._cfg.paths.manifest_csv
        manifest_path.parent.mkdir(parents=True, exist_ok=True)

        fieldnames = list(rows_with_splits[0].keys())
        with manifest_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows_with_splits)

        return manifest_path

    def _infer_target_class(self, img_path: Path) -> str | None:
        mapping = self._cfg.dataset.class_mapping_6_to_4
        for part in reversed(img_path.parts[:-1]):
            if part in mapping:
                return mapping[part]
        return None

    @staticmethod
    def _infer_city(img_path: Path) -> str:
        known = ("Delhi", "Bengaluru", "Mumbai", "Kolkata", "Tamil Nadu", "Biratnagar", "Kathmandu")
        joined = " ".join(img_path.parts)
        for city in known:
            if city.lower() in joined.lower():
                return city
        return "Unknown"

    @staticmethod
    def _parse_datetime_iso(sensor: dict[str, Any]) -> str:
        """Bangun ISO datetime ``YYYY-MM-DDTHH:MM`` dari kolom Year/Month/Day/Hour Kaggle CSV."""
        direct = str(sensor.get("Datetime") or sensor.get("Date") or "").strip()
        if direct:
            return direct
        y, m, d = sensor.get("Year"), sensor.get("Month"), sensor.get("Day")
        if not (y and m and d):
            return ""
        hour_raw = str(sensor.get("Hour") or "12:00").strip()
        parts = hour_raw.split(":")
        try:
            hh = int(float(parts[0]))
            mm = int(float(parts[1])) if len(parts) > 1 else 0
            return f"{int(float(y)):04d}-{int(float(m)):02d}-{int(float(d)):02d}T{hh:02d}:{mm:02d}"
        except (TypeError, ValueError):
            return ""

    @staticmethod
    def _find_sensor_csv(source_dir: Path) -> Path | None:
        # Prioritaskan IND_and_Nep_AQI_Dataset.csv di source_dir atau parent-nya (Combined_Dataset/)
        for search_root in (source_dir, source_dir.parent):
            preferred = search_root / "IND_and_Nep_AQI_Dataset.csv"
            if preferred.exists():
                return preferred
        for candidate in source_dir.rglob("*.csv"):
            return candidate
        return None

    @staticmethod
    def _load_optional_sensor_csv(csv_path: Path | None) -> dict[str, dict[str, Any]]:
        if csv_path is None or not csv_path.exists():
            return {}
        lookup: dict[str, dict[str, Any]] = {}
        with csv_path.open("r", encoding="utf-8", errors="ignore") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                fname = (
                    row.get("Filename")
                    or row.get("filename")
                    or row.get("Image_Name")
                    or row.get("image_name")
                )
                if fname:
                    lookup[Path(fname).name] = row
        return lookup
