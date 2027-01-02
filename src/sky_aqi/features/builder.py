"""Titik Serah M2: Perakitan ``sky_aqi_features.csv`` & versi terkompresi JPEG (DIP)."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any

from sky_aqi.config import ProjectConfig
from sky_aqi.features.cpcb import to_ugm3
from sky_aqi.features.ispu import calculate_ispu_from_pollutants
from sky_aqi.features.optical import SkyOpticalFeatureExtractor
from sky_aqi.features.weather import NullWeatherProvider, OpenMeteoWeatherProvider
from sky_aqi.guardrails import validate_feature_table_contract
from sky_aqi.interfaces import OpticalFeatureExtractor, WeatherProvider


def _to_float_or_none(value: Any) -> float | None:
    if value is None or str(value).strip() == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


class FeatureTableBuilder:
    """Merakit tabel fitur Titik Serah (Kommul -> PSD) dengan validasi kontrak ketat."""

    def __init__(
        self,
        config: ProjectConfig,
        extractor: OpticalFeatureExtractor | None = None,
        weather_provider: WeatherProvider | None = None,
    ) -> None:
        self._cfg = config
        self._extractor = extractor or SkyOpticalFeatureExtractor(
            patch_size=config.features.dark_channel_patch_size,
            fft_radius_ratio=config.features.fft_high_freq_radius_ratio,
        )
        if weather_provider is not None:
            self._weather = weather_provider
        elif config.features.open_meteo.enabled:
            self._weather = OpenMeteoWeatherProvider(
                config.features.open_meteo, cache_path=config.paths.weather_cache_json
            )
        else:
            self._weather = NullWeatherProvider()

    def build_all(self) -> tuple[Path, Path]:
        """Hasilkan ``sky_aqi_features.csv`` (baseline) & ``sky_aqi_features_q{Q}.csv`` sesuai config."""
        base_csv = self._build_one(
            out_name="sky_aqi_features.csv", jpeg_quality=None
        )
        q = self._cfg.features.compressed_eval_jpeg_quality
        q_csv = self._build_one(
            out_name=f"sky_aqi_features_q{q}.csv", jpeg_quality=q
        )
        return base_csv, q_csv

    def _build_one(self, out_name: str, jpeg_quality: int | None) -> Path:
        import numpy as np
        from PIL import Image, ImageOps

        manifest_path = self._cfg.paths.manifest_csv
        if not manifest_path.exists():
            raise FileNotFoundError(f"Manifest belum tersedia: {manifest_path}")

        with manifest_path.open("r", encoding="utf-8") as handle:
            manifest_rows = list(csv.DictReader(handle))

        target_size = self._cfg.pipeline.baseline_size
        out_rows: list[dict[str, Any]] = []

        for mrow in manifest_rows:
            img_path = self._cfg.root_dir / mrow["rel_path"]
            with Image.open(img_path) as im:
                rgb_im = ImageOps.exif_transpose(im).convert("RGB").resize(
                    target_size, resample=Image.Resampling.BICUBIC
                )
                if jpeg_quality is not None:
                    buf = io.BytesIO()
                    rgb_im.save(buf, format="JPEG", quality=jpeg_quality)
                    with Image.open(io.BytesIO(buf.getvalue())) as dec:
                        arr = np.asarray(dec.convert("RGB"), dtype=np.uint8)
                else:
                    arr = np.asarray(rgb_im, dtype=np.uint8)

            optical_feats = self._extractor.extract(arr)
            weather_feats = self._weather.get_hourly_weather(
                mrow.get("city", ""), mrow.get("datetime_iso", "")
            )

            pollutants = {
                "PM2.5": _to_float_or_none(mrow.get("pm25_ugm3")),
                "PM10": _to_float_or_none(mrow.get("pm10_ugm3")),
                "SO2": _to_float_or_none(mrow.get("so2_ugm3")),
                "CO": _to_float_or_none(mrow.get("co_ugm3")),
                "O3": _to_float_or_none(mrow.get("o3_ugm3")),
                "NO2": _to_float_or_none(mrow.get("no2_ugm3")),
            }
            # Angka India adalah skor sub-indeks CPCB, jadi dikembalikan dulu ke µg/m³ (lihat cpcb.py).
            # Hanya PM2.5 dan PM10 yang dipakai: satuan CO berbeda antar kota, dan titik batas
            # sub-indeks SO2, O3, NO2 belum diverifikasi.
            concentrations = {
                name: None if pollutants[name] is None
                else round(to_ugm3(name, pollutants[name], mrow.get("city", "")), 2)
                for name in ("PM2.5", "PM10")
            }  # fmt: skip
            ispu = calculate_ispu_from_pollutants(concentrations)

            combined: dict[str, Any] = {
                "image_id": mrow["image_id"],
                "city": mrow.get("city", ""),
                "datetime_iso": mrow.get("datetime_iso", ""),
                "location_day_group": mrow.get("location_day_group", ""),
                "split": mrow["split"],
                "aqi_orig": mrow.get("aqi_orig", ""),
                "aqi_class_6": mrow.get("aqi_class_6", ""),
                "aqi_class_4": mrow["aqi_class_4"],
                "pm25_ugm3": pollutants["PM2.5"],
                "pm10_ugm3": pollutants["PM10"],
                "so2_ugm3": pollutants["SO2"],
                "co_ugm3": pollutants["CO"],
                "o3_ugm3": pollutants["O3"],
                "no2_ugm3": pollutants["NO2"],
                "pm25_conc_ugm3": concentrations["PM2.5"],
                "pm10_conc_ugm3": concentrations["PM10"],
                **optical_feats,
                **weather_feats,
                "ispu_pm25": ispu.sub_indices["PM2.5"],
                "ispu_pm10": ispu.sub_indices["PM10"],
                "ispu_so2": ispu.sub_indices["SO2"],
                "ispu_co": ispu.sub_indices["CO"],
                "ispu_o3": ispu.sub_indices["O3"],
                "ispu_no2": ispu.sub_indices["NO2"],
                "ispu_max": ispu.ispu_max,
                "ispu_category": ispu.category,
                "ispu_critical_param": ispu.critical_parameter,
            }
            out_rows.append(combined)

        # Guardrail keras: verifikasi 0 NaN pada fitur optik & kecocokan manifest sebelum simpan
        validate_feature_table_contract(
            out_rows, manifest_ids=[r["image_id"] for r in manifest_rows]
        )

        out_path = self._cfg.paths.features_dir / out_name
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(out_rows[0].keys()))
            writer.writeheader()
            writer.writerows(out_rows)

        return out_path
