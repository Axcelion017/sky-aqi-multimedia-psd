"""5-stage Multimedia Pipeline orchestrator with DIP, guardrails & auto-logging (PIC: Michael)."""

from __future__ import annotations

import csv
import json
import time
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from sky_aqi.config import ProjectConfig
from sky_aqi.guardrails import (
    assert_no_split_leakage,
    assert_not_in_raw_dir,
    enforce_determinism,
)
from sky_aqi.interfaces import ImageRecord, ImageStage, StageMetrics
from sky_aqi.multimedia.stages import (
    ColorAndTrainAugmentStage,
    ExifOrientRGBStage,
    NormalizeStage,
    ResizeStage,
)


class MultimediaPipelineRunner:
    """Menjalankan pipeline prapemrosesan citra 5 tahap wajib secara deterministik."""

    def __init__(self, config: ProjectConfig, stages: Sequence[ImageStage] | None = None) -> None:
        self._cfg = config
        self._stages: list[ImageStage] = (
            list(stages)
            if stages is not None
            else [
                ExifOrientRGBStage(),
                ResizeStage(config.pipeline.baseline_size, config.pipeline.resize_interpolation),
                ColorAndTrainAugmentStage(config.pipeline.augmentation, seed=config.random_seed),
                NormalizeStage(config.pipeline.normalize_range),
            ]
        )

    def run(self) -> Path:
        """Proses seluruh citra di manifest, simpan hasil ke ``data/processed/`` & catat log."""
        from PIL import Image

        enforce_determinism(self._cfg.random_seed)
        manifest_path = self._cfg.paths.manifest_csv
        if not manifest_path.exists():
            raise FileNotFoundError(f"Manifest belum ada: {manifest_path}")

        with manifest_path.open("r", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))

        # Tahap 2 Wajib: Verifikasi integritas split SEBELUM tahap augmentasi berjalan
        t_split0 = time.perf_counter()
        assert_no_split_leakage(
            rows,
            id_key="image_id",
            split_key="split",
            group_key=self._cfg.split.group_column,
        )
        split_elapsed = time.perf_counter() - t_split0

        stage_timers: dict[str, float] = {stage.name: 0.0 for stage in self._stages}
        total_in_bytes = 0
        total_out_bytes = 0
        out_root = self._cfg.paths.processed_dir

        for row in rows:
            src_path = self._cfg.root_dir / row["rel_path"]
            total_in_bytes += src_path.stat().st_size

            record = ImageRecord(
                image_id=row["image_id"],
                split=row["split"],
                aqi_class_4=row["aqi_class_4"],
                source_path=src_path,
                image_rgb=None,
            )

            for stage in self._stages:
                t0 = time.perf_counter()
                record = stage.process(record)
                stage_timers[stage.name] += time.perf_counter() - t0

            dst_path = out_root / record.split / record.aqi_class_4 / f"{record.image_id}.png"
            # Guardrail keras: pastikan tujuan BUKAN di dalam folder raw_600
            assert_not_in_raw_dir(dst_path, self._cfg.paths.raw_dir)
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(record.image_rgb).save(dst_path, format=self._cfg.pipeline.output_format)
            total_out_bytes += dst_path.stat().st_size

        metrics: list[StageMetrics] = [
            StageMetrics(
                stage_name="stage_2_verify_anti_leakage_split",
                processed_count=len(rows),
                elapsed_seconds=round(split_elapsed, 4),
                input_bytes=total_in_bytes,
                output_bytes=total_in_bytes,
            )
        ]
        for stage in self._stages:
            metrics.append(
                StageMetrics(
                    stage_name=stage.name,
                    processed_count=len(rows),
                    elapsed_seconds=round(stage_timers[stage.name], 4),
                    input_bytes=total_in_bytes,
                    output_bytes=total_out_bytes,
                )
            )

        log_payload = {
            "total_images": len(rows),
            "input_total_mb": round(total_in_bytes / (1024 * 1024), 3),
            "output_total_mb": round(total_out_bytes / (1024 * 1024), 3),
            "stages": [asdict(m) for m in metrics],
        }
        log_path = self._cfg.paths.logs_dir / "pipeline_benchmark.json"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(json.dumps(log_payload, indent=2), encoding="utf-8")
        return log_path
