"""Unit tests for runtime guardrails, anti-leakage splitter, Bagian A math & ISPU 14/2020.

Dapat dijalankan langsung tanpa perlu mengunduh dataset Kaggle terlebih dahulu:
    PYTHONPATH=src python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import math
import tempfile
import unittest
from pathlib import Path

from sky_aqi.config import SplitConfig
from sky_aqi.data.splitter import StratifiedAntiLeakageSplitter
from sky_aqi.features.ispu import calculate_ispu_from_pollutants, compute_sub_index
from sky_aqi.guardrails import (
    AntiLeakageError,
    DatasetContractError,
    DimensionMismatchError,
    ReadOnlyDataError,
    assert_aligned_image_dimensions,
    assert_augmentation_allowed,
    assert_no_split_leakage,
    assert_not_in_raw_dir,
    validate_feature_table_contract,
)
from sky_aqi.multimedia.audit import compute_technical_metrics


class TestGuardrails(unittest.TestCase):
    def test_augmentation_allowed_only_on_train(self) -> None:
        assert_augmentation_allowed("train")
        with self.assertRaises(AntiLeakageError):
            assert_augmentation_allowed("val")
        with self.assertRaises(AntiLeakageError):
            assert_augmentation_allowed("test")

    def test_split_leakage_detection_on_id_and_group(self) -> None:
        valid_rows = [
            {"image_id": "img_1", "split": "train", "grp": "Delhi_2023-01-01T08"},
            {"image_id": "img_2", "split": "test", "grp": "Delhi_2023-01-02T09"},
        ]
        assert_no_split_leakage(valid_rows, group_key="grp")

        leaked_group = [
            {"image_id": "img_1", "split": "train", "grp": "Delhi_2023-01-01T08"},
            {"image_id": "img_2", "split": "test", "grp": "Delhi_2023-01-01T08"},
        ]
        with self.assertRaises(AntiLeakageError):
            assert_no_split_leakage(leaked_group, group_key="grp")

    def test_raw_dir_read_only_protection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw_dir = root / "raw_600"
            proc_dir = root / "processed"
            raw_dir.mkdir()
            proc_dir.mkdir()

            assert_not_in_raw_dir(proc_dir / "train" / "good_001.png", raw_dir)
            with self.assertRaises(ReadOnlyDataError):
                assert_not_in_raw_dir(raw_dir / "Good" / "good_001.jpg", raw_dir)

    def test_aligned_dimensions_required_for_psnr_ssim(self) -> None:
        assert_aligned_image_dimensions((224, 224, 3), (224, 224, 3))
        with self.assertRaises(DimensionMismatchError):
            assert_aligned_image_dimensions((224, 224, 3), (64, 64, 3))

    def test_feature_table_contract_rejects_nan(self) -> None:
        good_row = {
            "image_id": "good_001",
            "split": "train",
            "aqi_class_4": "Good",
            "dark_channel_mean": 0.12,
            "dark_channel_p90": 0.25,
            "laplacian_var": 120.5,
            "hsv_sat_mean": 0.45,
            "hsv_val_mean": 0.72,
            "lab_l_std": 18.4,
            "fft_high_freq_energy": 0.08,
            "haze_contrast_ratio": 0.0065,
        }
        validate_feature_table_contract([good_row], manifest_ids=["good_001"])

        bad_row = dict(good_row, dark_channel_mean=float("nan"))
        with self.assertRaises(DatasetContractError):
            validate_feature_table_contract([bad_row], manifest_ids=["good_001"])


class TestSplitterAndBagianA(unittest.TestCase):
    def test_stratified_splitter_balanced_and_leak_free(self) -> None:
        rows = []
        for cls in ("Good", "Moderate", "Unhealthy", "Severe"):
            for i in range(20):
                rows.append(
                    {
                        "image_id": f"{cls}_{i:03d}",
                        "aqi_class_4": cls,
                        "location_hour_group": f"City_{cls}_{i}",
                    }
                )
        cfg = SplitConfig(0.70, 0.15, 0.15, "aqi_class_4", "location_hour_group")
        out = StratifiedAntiLeakageSplitter(cfg, seed=42).assign_splits(rows)
        self.assertEqual(len(out), 80)
        assert_no_split_leakage(out, group_key="location_hour_group")
        # Pastikan setiap kelas muncul di train, val, dan test
        for cls in ("Good", "Moderate", "Unhealthy", "Severe"):
            splits_for_cls = {r["split"] for r in out if r["aqi_class_4"] == cls}
            self.assertEqual(splits_for_cls, {"train", "val", "test"})

    def test_exact_224x224_technical_metrics(self) -> None:
        # Verifikasi angka eksak 224x224 RGB 24-bit sesuai dokumen laporan Kommul
        m = compute_technical_metrics(width=224, height=224, encoded_bytes=18000, channels=3, dpi=300)
        self.assertEqual(m.raw_bytes, 150_528)
        self.assertTrue(math.isclose(m.compression_ratio, 150_528 / 18_000, rel_tol=1e-6))
        self.assertTrue(math.isclose(m.print_width_in_300dpi, 224 / 300, rel_tol=1e-6))
        self.assertTrue(math.isclose(m.print_width_cm_300dpi, (224 / 300) * 2.54, rel_tol=1e-6))


class TestISPUPermenLHK14_2020(unittest.TestCase):
    def test_exact_breakpoints_and_categories(self) -> None:
        self.assertEqual(compute_sub_index("PM2.5", 15.5), 50.0)
        self.assertEqual(compute_sub_index("PM2.5", 55.4), 100.0)
        self.assertEqual(compute_sub_index("PM2.5", 150.4), 200.0)
        self.assertEqual(compute_sub_index("PM10", 50.0), 50.0)

        res = calculate_ispu_from_pollutants(
            {"PM2.5": 150.4, "PM10": 120.0, "SO2": 30.0, "CO": 1200.0, "O3": 80.0, "NO2": 40.0}
        )
        self.assertEqual(res.ispu_max, 200.0)
        self.assertEqual(res.category, "Tidak Sehat")
        self.assertEqual(res.critical_parameter, "PM2.5")


class TestPipelineStagesAndFormatSampling(unittest.TestCase):
    def test_stage4_converts_hsv_lab_and_preserves_brightness_when_delta_zero(self) -> None:
        import numpy as np

        from sky_aqi.config import AugmentationConfig
        from sky_aqi.interfaces import ImageRecord
        from sky_aqi.multimedia.stages import ColorAndTrainAugmentStage, NormalizeStage

        img = np.full((32, 32, 3), 120, dtype=np.uint8)
        rec = ImageRecord("img_1", "train", "Good", Path("dummy.jpg"), img)
        stage4 = ColorAndTrainAugmentStage(
            AugmentationConfig(enabled_on_train_only=True, horizontal_flip_prob=1.0, brightness_jitter_delta=0.0),
            seed=42,
        )
        out = stage4.process(rec)
        self.assertEqual(out.metadata["color_spaces_verified"], ("RGB", "HSV", "CIE_Lab"))
        self.assertTrue(out.metadata["augmented"])
        # Kecerahan tidak boleh berubah saat brightness_jitter_delta == 0.0
        self.assertEqual(int(out.image_rgb.mean()), 120)

        stage5 = NormalizeStage((0.0, 1.0))
        out5 = stage5.process(out)
        self.assertEqual(out5.metadata["normalized_tensor"].dtype, np.float32)
        self.assertAlmostEqual(out5.metadata["norm_max"], 120.0 / 255.0, places=5)

    def test_format_bench_samples_evenly_across_sessions(self) -> None:
        from sky_aqi.multimedia.format_bench import ImageFormatBenchmarker

        rows = (
            [{"image_id": f"g_{i}", "city": "Delhi", "datetime_iso": "2023-02-01T10:00", "aqi_class_4": "Good"} for i in range(50)]
            + [{"image_id": f"s_{i}", "city": "Mumbai", "datetime_iso": "2023-02-02T10:00", "aqi_class_4": "Severe"} for i in range(50)]
        )
        sampled = ImageFormatBenchmarker._sample_balanced_across_sessions(rows, limit=10, seed=42)
        classes = {r["aqi_class_4"] for r in sampled}
        self.assertEqual(len(sampled), 10)
        self.assertEqual(classes, {"Good", "Severe"})


if __name__ == "__main__":
    unittest.main()
