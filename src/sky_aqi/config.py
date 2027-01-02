"""Typed configuration loader and validator for ``config.yaml`` (SRP & DIP).

Seluruh modul lain bergantung pada objek :class:`ProjectConfig` yang bersifat
immutable (``frozen=True``) sehingga tidak ada parameter hardcode yang tersebar.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sky_aqi.guardrails import ConfigValidationError


@dataclass(frozen=True)
class PathsConfig:
    raw_dir: Path
    manifest_csv: Path
    processed_dir: Path
    indo_oob_dir: Path
    features_dir: Path
    tables_dir: Path
    figures_dir: Path
    logs_dir: Path
    models_dir: Path
    weather_cache_json: Path


@dataclass(frozen=True)
class DatasetConfig:
    source_name: str
    source_url: str
    native_resolution: tuple[int, int]
    use_full_dataset: bool
    samples_per_class: int
    target_classes_4: tuple[str, ...]
    class_mapping_6_to_4: dict[str, str]


@dataclass(frozen=True)
class SplitConfig:
    train_ratio: float
    val_ratio: float
    test_ratio: float
    stratify_column: str
    group_column: str


@dataclass(frozen=True)
class AugmentationConfig:
    enabled_on_train_only: bool
    horizontal_flip_prob: float
    brightness_jitter_delta: float


@dataclass(frozen=True)
class PipelineConfig:
    baseline_size: tuple[int, int]
    resize_interpolation: str
    output_format: str
    normalize_range: tuple[float, float]
    augmentation: AugmentationConfig


@dataclass(frozen=True)
class ExperimentsConfig:
    eval_split: str
    reference_size: tuple[int, int]
    resolutions_px: tuple[int, ...]
    jpeg_qualities: tuple[int, ...]
    bit_depths: tuple[int, ...]
    artifact_sample_count: int
    crop_box_ratio: tuple[float, float, float, float]
    eval_max_per_session: int | None = None  # None = pakai semua foto


@dataclass(frozen=True)
class FormatBenchmarkConfig:
    sample_limit: int
    jpeg_qualities: tuple[int, ...]
    webp_qualities: tuple[int, ...]


@dataclass(frozen=True)
class OpenMeteoConfig:
    enabled: bool
    base_url: str
    timeout_seconds: int
    hourly_variables: tuple[str, ...]
    city_coordinates: dict[str, tuple[float, float]]


@dataclass(frozen=True)
class FeaturesConfig:
    dark_channel_patch_size: int
    fft_high_freq_radius_ratio: float
    compressed_eval_jpeg_quality: int
    open_meteo: OpenMeteoConfig


@dataclass(frozen=True)
class ProjectConfig:
    root_dir: Path
    name: str
    random_seed: int
    paths: PathsConfig
    dataset: DatasetConfig
    split: SplitConfig
    pipeline: PipelineConfig
    experiments: ExperimentsConfig
    format_benchmark: FormatBenchmarkConfig
    features: FeaturesConfig

    @classmethod
    def from_yaml(cls, config_path: str | Path) -> ProjectConfig:
        """Muat ``config.yaml`` dan jalankan validasi ketat saat startup."""
        try:
            import yaml
        except ImportError as exc:
            raise ImportError(
                "PyYAML belum terinstal. Jalankan `.venv/bin/pip install -r requirements.txt`."
            ) from exc

        path = Path(config_path).resolve()
        if not path.exists():
            raise ConfigValidationError(f"Berkas konfigurasi tidak ditemukan: {path}")

        with path.open("r", encoding="utf-8") as handle:
            raw: dict[str, Any] = yaml.safe_load(handle) or {}

        return cls.from_dict(raw, root_dir=path.parent)

    @classmethod
    def from_dict(cls, raw: dict[str, Any], root_dir: Path) -> ProjectConfig:
        """Bangun dan validasi ``ProjectConfig`` dari dictionary Python."""
        try:
            proj = raw["project"]
            p = raw["paths"]
            ds = raw["dataset"]
            sp = raw["split"]
            pl = raw["pipeline"]
            aug = pl["augmentation"]
            exp = raw["experiments_3x3"]
            fb = raw["format_benchmark"]
            ft = raw["features"]
            om = ft["open_meteo"]
        except KeyError as exc:
            raise ConfigValidationError(f"Key wajib tidak ada di config.yaml: {exc}") from exc

        def _res(rel: str) -> Path:
            candidate = Path(rel)
            return candidate if candidate.is_absolute() else (root_dir / candidate)

        cfg = cls(
            root_dir=root_dir,
            name=str(proj["name"]),
            random_seed=int(proj["random_seed"]),
            paths=PathsConfig(
                raw_dir=_res(p["raw_dir"]),
                manifest_csv=_res(p["manifest_csv"]),
                processed_dir=_res(p["processed_dir"]),
                indo_oob_dir=_res(p["indo_oob_dir"]),
                features_dir=_res(p["features_dir"]),
                tables_dir=_res(p["tables_dir"]),
                figures_dir=_res(p["figures_dir"]),
                logs_dir=_res(p["logs_dir"]),
                models_dir=_res(p["models_dir"]),
                weather_cache_json=_res(p["weather_cache_json"]),
            ),
            dataset=DatasetConfig(
                source_name=str(ds["source_name"]),
                source_url=str(ds["source_url"]),
                native_resolution=(int(ds["native_resolution"][0]), int(ds["native_resolution"][1])),
                use_full_dataset=bool(ds.get("use_full_dataset", False)),
                samples_per_class=int(ds["samples_per_class"]),
                target_classes_4=tuple(str(c) for c in ds["target_classes_4"]),
                class_mapping_6_to_4={str(k): str(v) for k, v in ds["class_mapping_6_to_4"].items()},
            ),
            split=SplitConfig(
                train_ratio=float(sp["train_ratio"]),
                val_ratio=float(sp["val_ratio"]),
                test_ratio=float(sp["test_ratio"]),
                stratify_column=str(sp["stratify_column"]),
                group_column=str(sp["group_column"]),
            ),
            pipeline=PipelineConfig(
                baseline_size=(int(pl["baseline_size"][0]), int(pl["baseline_size"][1])),
                resize_interpolation=str(pl["resize_interpolation"]),
                output_format=str(pl["output_format"]).upper(),
                normalize_range=(float(pl["normalize_range"][0]), float(pl["normalize_range"][1])),
                augmentation=AugmentationConfig(
                    enabled_on_train_only=bool(aug["enabled_on_train_only"]),
                    horizontal_flip_prob=float(aug["horizontal_flip_prob"]),
                    brightness_jitter_delta=float(aug["brightness_jitter_delta"]),
                ),
            ),
            experiments=ExperimentsConfig(
                eval_split=str(exp["eval_split"]),
                reference_size=(int(exp["reference_size"][0]), int(exp["reference_size"][1])),
                resolutions_px=tuple(int(v) for v in exp["resolutions_px"]),
                jpeg_qualities=tuple(int(v) for v in exp["jpeg_qualities"]),
                bit_depths=tuple(int(v) for v in exp["bit_depths"]),
                artifact_sample_count=int(exp["artifact_sample_count"]),
                crop_box_ratio=(
                    float(exp["crop_box_ratio"][0]),
                    float(exp["crop_box_ratio"][1]),
                    float(exp["crop_box_ratio"][2]),
                    float(exp["crop_box_ratio"][3]),
                ),
                eval_max_per_session=(
                    int(exp["eval_max_per_session"]) if exp.get("eval_max_per_session") else None
                ),
            ),
            format_benchmark=FormatBenchmarkConfig(
                sample_limit=int(fb["sample_limit"]),
                jpeg_qualities=tuple(int(q) for q in fb["jpeg_qualities"]),
                webp_qualities=tuple(int(q) for q in fb["webp_qualities"]),
            ),
            features=FeaturesConfig(
                dark_channel_patch_size=int(ft["dark_channel_patch_size"]),
                fft_high_freq_radius_ratio=float(ft["fft_high_freq_radius_ratio"]),
                compressed_eval_jpeg_quality=int(ft["compressed_eval_jpeg_quality"]),
                open_meteo=OpenMeteoConfig(
                    enabled=bool(om["enabled"]),
                    base_url=str(om["base_url"]),
                    timeout_seconds=int(om["timeout_seconds"]),
                    hourly_variables=tuple(str(v) for v in om["hourly_variables"]),
                    city_coordinates={
                        str(city): (float(coords[0]), float(coords[1]))
                        for city, coords in om["city_coordinates"].items()
                    },
                ),
            ),
        )
        cfg.validate()
        return cfg

    def validate(self) -> None:
        """Pastikan seluruh angka & aturan metodologi valid sebelum eksekusi."""
        ratio_sum = self.split.train_ratio + self.split.val_ratio + self.split.test_ratio
        if abs(ratio_sum - 1.0) > 1e-6:
            raise ConfigValidationError(
                f"Total rasio split (train+val+test) harus 1.0, ditemukan {ratio_sum:.4f}."
            )
        if not self.pipeline.augmentation.enabled_on_train_only:
            raise ConfigValidationError(
                "GUARDRAIL: `enabled_on_train_only` harus true agar tidak terjadi data leakage."
            )
        if not self.dataset.use_full_dataset and self.dataset.samples_per_class < 50:
            raise ConfigValidationError(
                "Minimal 50 citra/kelas (total >= 200 citra) sesuai syarat Komputasi Multimedia."
            )
        for q in self.experiments.jpeg_qualities:
            if not (1 <= q <= 100):
                raise ConfigValidationError(f"JPEG quality harus di rentang 1..100, ditemukan {q}.")
        for b in self.experiments.bit_depths:
            if not (1 <= b <= 8):
                raise ConfigValidationError(f"Bit depth harus di rentang 1..8, ditemukan {b}.")
        if self.features.dark_channel_patch_size % 2 == 0 or self.features.dark_channel_patch_size < 3:
            raise ConfigValidationError("`dark_channel_patch_size` harus bilangan ganjil >= 3.")
