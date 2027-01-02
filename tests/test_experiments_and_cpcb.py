"""Uji Bagian C (OFAT) dan konversi CPCB memakai citra buatan, tanpa dataset Kaggle."""

from __future__ import annotations

import dataclasses
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

from sky_aqi.config import ProjectConfig
from sky_aqi.features.cpcb import subindex_to_ugm3, to_ugm3
from sky_aqi.multimedia.experiments import (
    BitDepthStrategy,
    JpegQualityStrategy,
    OFATExperimentRunner,
    ResolutionStrategy,
    blocking_index,
    pick_rows,
)

ROOT = Path(__file__).resolve().parent.parent


def fake_sky(seed: int, size: int = 224) -> np.ndarray:
    """Langit bergradasi halus dengan siluet gedung di bagian bawah."""
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, size)[:, None]
    sky = np.stack([90 + 90 * y, 130 + 70 * y, 200 + 30 * y], axis=2) * np.ones((1, size, 1))
    for x in range(5, size, 27):  # sengaja tidak sejajar dengan blok 8x8
        sky[size - rng.integers(30, 80) :, x : x + 20] = rng.integers(40, 110)
    return np.clip(sky + rng.normal(0, 1.0, sky.shape), 0, 255).astype(np.uint8)


class TestStrategies(unittest.TestCase):
    def setUp(self) -> None:
        self.image = fake_sky(0)

    def test_output_always_aligned_with_reference(self) -> None:
        for strategy in (ResolutionStrategy(64), JpegQualityStrategy(10), BitDepthStrategy(4)):
            degraded, size_bytes = strategy.apply(self.image)
            self.assertEqual(degraded.shape, self.image.shape)
            self.assertGreater(size_bytes, 0)

    def test_baseline_levels_do_not_change_the_image(self) -> None:
        for strategy in (ResolutionStrategy(224), BitDepthStrategy(8)):
            np.testing.assert_array_equal(strategy.apply(self.image)[0], self.image)

    def test_quantization_keeps_brightness_and_level_count(self) -> None:
        ramp = np.repeat(np.arange(256, dtype=np.uint8)[None, :, None], 3, axis=2)
        quantized, _ = BitDepthStrategy(4).apply(ramp)
        self.assertEqual(np.unique(quantized).size, 16)
        self.assertEqual((quantized.min(), quantized.max()), (0, 255))
        self.assertAlmostEqual(float(quantized.mean()), float(ramp.mean()), delta=0.5)

    def test_low_jpeg_quality_raises_blocking_index(self) -> None:
        clean = blocking_index(self.image)
        blocky = blocking_index(JpegQualityStrategy(10).apply(self.image)[0])
        self.assertGreater(blocky, clean)


class TestSamplingAndRunner(unittest.TestCase):
    def test_pick_rows_caps_each_session(self) -> None:
        rows = [
            {"city": c, "datetime_iso": "2023-02-01T08:30", "split": s, "id": str(i)}
            for c, s, n in (("A", "train", 40), ("B", "test", 3))
            for i in range(n)
        ]
        self.assertEqual(len(pick_rows(rows, "all", 5, seed=42)), 8)
        self.assertEqual(len(pick_rows(rows, "test", 5, seed=42)), 3)
        self.assertEqual(pick_rows(rows, "all", 5, 42), pick_rows(rows, "all", 5, 42))

    def test_runner_writes_table_and_figures(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = []
            for i, cls in enumerate(["Good", "Good", "Severe", "Severe"]):
                Image.fromarray(fake_sky(i)).save(root / f"{i}.png")
                rows.append(
                    {"image_id": str(i), "rel_path": f"{i}.png", "city": cls, "split": "test",
                     "datetime_iso": f"2023-02-0{i + 1}T08:30", "aqi_class_4": cls}
                )  # fmt: skip
            pd.DataFrame(rows).to_csv(root / "manifest.csv", index=False)

            cfg = ProjectConfig.from_yaml(ROOT / "config.yaml")
            paths = dataclasses.replace(
                cfg.paths, manifest_csv=root / "manifest.csv",
                tables_dir=root / "tables", figures_dir=root / "figures",
            )  # fmt: skip
            out = OFATExperimentRunner(dataclasses.replace(cfg, root_dir=root, paths=paths)).run()

            table = pd.read_csv(out)
            self.assertEqual(len(table), 9)
            self.assertTrue((table["n_sessions"] == 4).all())
            jpeg = table[table["parameter"] == "jpeg_quality"]
            self.assertTrue(jpeg["ssim_mean"].is_monotonic_decreasing)
            for name in ("exp_3x3_tradeoff", "artifact_banding", "artifact_blocking", "artifact_resolution"):
                self.assertTrue((root / "figures" / f"{name}.png").exists(), name)


class TestCPCBConversion(unittest.TestCase):
    def test_breakpoints_and_nepal_is_untouched(self) -> None:
        self.assertEqual(subindex_to_ugm3("PM2.5", 100), 60.0)
        self.assertEqual(subindex_to_ugm3("PM2.5", 200), 90.0)
        self.assertEqual(subindex_to_ugm3("PM10", 200), 250.0)
        self.assertEqual(to_ugm3("PM2.5", 70.08, "Biratnagar, Nepal"), 70.08)

    def test_conversion_removes_impossible_pm25_above_pm10(self) -> None:
        manifest = pd.read_csv(ROOT / "data" / "dataset_manifest.csv")
        sessions = manifest.groupby(["city", "datetime_iso"]).first().reset_index()
        self.assertEqual(int((sessions["pm25_ugm3"] > sessions["pm10_ugm3"]).sum()), 35)
        pm25 = [to_ugm3("PM2.5", v, c) for v, c in zip(sessions["pm25_ugm3"], sessions["city"], strict=True)]
        pm10 = [to_ugm3("PM10", v, c) for v, c in zip(sessions["pm10_ugm3"], sessions["city"], strict=True)]
        self.assertEqual(sum(a > b for a, b in zip(pm25, pm10, strict=True)), 0)


if __name__ == "__main__":
    unittest.main()
