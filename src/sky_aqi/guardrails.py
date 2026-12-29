"""Runtime safety guardrails to prevent methodology & data-integrity mistakes.

Modul ini mencegah 5 kesalahan fatal yang paling sering menjatuhkan nilai Final Project:
1. Data leakage (augmentasi pada val/test atau overlap image_id/grup lintas split).
2. Penulisan/penghapusan tidak sengaja di folder data mentah (``data/raw_600/``).
3. Perhitungan PSNR/SSIM antara dua citra yang dimensinya belum disejajarkan.
4. Pengiriman tabel Titik Serah (``sky_aqi_features.csv``) yang mengandung NaN/Inf
   atau tidak konsisten dengan ``dataset_manifest.csv``.
5. Konfigurasi tidak valid (mis. rasio split != 1.0).
"""

from __future__ import annotations

import math
import random
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any


class GuardrailError(RuntimeError):
    """Base exception untuk pelanggaran aturan proyek."""


class ConfigValidationError(GuardrailError):
    """Dilempar saat ``config.yaml`` melanggar aturan validasi."""


class AntiLeakageError(GuardrailError):
    """Dilempar saat terdeteksi potensi kebocoran data (data leakage)."""


class ReadOnlyDataError(GuardrailError):
    """Dilempar saat kode mencoba menulis atau mengubah folder data mentah."""


class DimensionMismatchError(GuardrailError):
    """Dilempar saat PSNR/SSIM dihitung pada dua citra dengan shape berbeda."""


class DatasetContractError(GuardrailError):
    """Dilempar saat tabel Titik Serah ``sky_aqi_features.csv`` melanggar kontrak skema."""


VALID_SPLITS = frozenset({"train", "val", "test"})

REQUIRED_OPTICAL_COLUMNS = (
    "dark_channel_mean",
    "dark_channel_p90",
    "laplacian_var",
    "hsv_sat_mean",
    "hsv_val_mean",
    "lab_l_std",
    "fft_high_freq_energy",
    "haze_contrast_ratio",
)

REQUIRED_FEATURE_TABLE_COLUMNS = (
    "image_id",
    "split",
    "aqi_class_4",
    *REQUIRED_OPTICAL_COLUMNS,
)


def enforce_determinism(seed: int) -> None:
    """Kunci random seed Python (dan NumPy jika terinstal) agar hasil dapat direproduksi."""
    random.seed(seed)
    try:
        import numpy as np

        np.random.seed(seed)
    except ImportError:
        pass


def assert_augmentation_allowed(split_name: str) -> None:
    """Blokir augmentasi bila citra bukan berasal dari split ``train``."""
    if split_name not in VALID_SPLITS:
        raise AntiLeakageError(
            f"Split tidak dikenal '{split_name}'. Wajib salah satu dari {sorted(VALID_SPLITS)}."
        )
    if split_name != "train":
        raise AntiLeakageError(
            f"GUARDRAIL ANTI-LEAKAGE: Augmentasi DILARANG pada split '{split_name}'. "
            "Augmentasi hanya diizinkan pada split 'train' setelah pemisahan dataset."
        )


def assert_no_split_leakage(
    records: Sequence[Mapping[str, Any]],
    id_key: str = "image_id",
    split_key: str = "split",
    group_key: str | None = None,
) -> None:
    """Verifikasi 0 overlap ``image_id`` (dan opsional ``group_key``) antar train/val/test."""
    seen_ids: dict[str, str] = {}
    seen_groups: dict[str, str] = {}

    for row in records:
        split = str(row.get(split_key, "")).strip()
        if split not in VALID_SPLITS:
            raise AntiLeakageError(f"Nilai split tidak valid: '{split}' pada baris {row.get(id_key)}")

        img_id = str(row.get(id_key, "")).strip()
        if not img_id:
            raise AntiLeakageError("Ditemukan baris tanpa `image_id`.")

        if img_id in seen_ids and seen_ids[img_id] != split:
            raise AntiLeakageError(
                f"GUARDRAIL ANTI-LEAKAGE: image_id '{img_id}' muncul di split "
                f"'{seen_ids[img_id]}' dan '{split}'."
            )
        seen_ids[img_id] = split

        if group_key and row.get(group_key):
            grp = str(row[group_key]).strip()
            if grp in seen_groups and seen_groups[grp] != split:
                raise AntiLeakageError(
                    f"GUARDRAIL ANTI-LEAKAGE: grup '{grp}' bocor lintas split "
                    f"('{seen_groups[grp]}' vs '{split}')."
                )
            seen_groups[grp] = split


def assert_not_in_raw_dir(target_path: str | Path, raw_dir: str | Path) -> None:
    """Cegah penulisan/penimpaan berkas apa pun di dalam folder data mentah."""
    target = Path(target_path).resolve()
    raw = Path(raw_dir).resolve()
    try:
        target.relative_to(raw)
    except ValueError:
        return
    raise ReadOnlyDataError(
        f"GUARDRAIL READ-ONLY: Dilarang menulis atau memodifikasi berkas di dalam folder "
        f"data mentah ({raw}). Target yang ditolak: {target}"
    )


def assert_aligned_image_dimensions(ref_shape: Sequence[int], test_shape: Sequence[int]) -> None:
    """Wajibkan dimensi & kanal identik sebelum menghitung PSNR/SSIM (Bagian C Kommul)."""
    ref_t = tuple(int(x) for x in ref_shape)
    test_t = tuple(int(x) for x in test_shape)
    if ref_t != test_t:
        raise DimensionMismatchError(
            f"GUARDRAIL PSNR/SSIM: Dimensi citra referensi {ref_t} != citra uji {test_t}. "
            "Upscale citra uji kembali ke ukuran referensi (mis. 224x224) sebelum mengukur PSNR/SSIM."
        )
    if len(ref_t) not in (2, 3):
        raise DimensionMismatchError(f"Shape citra tidak valid untuk PSNR/SSIM: {ref_t}")


def validate_feature_table_contract(
    feature_rows: Sequence[Mapping[str, Any]],
    manifest_ids: Iterable[str],
    required_columns: Sequence[str] = REQUIRED_FEATURE_TABLE_COLUMNS,
) -> None:
    """Validasi kontrak Titik Serah M2 (``sky_aqi_features.csv``) sebelum diserahkan ke PSD."""
    expected_ids = set(manifest_ids)
    if not feature_rows:
        raise DatasetContractError("Tabel fitur kosong — tidak boleh diserahkan ke PSD.")

    first_keys = set(feature_rows[0].keys())
    missing_cols = [col for col in required_columns if col not in first_keys]
    if missing_cols:
        raise DatasetContractError(f"Kolom wajib tidak ditemukan di tabel fitur: {missing_cols}")

    assert_no_split_leakage(feature_rows)

    actual_ids = {str(r["image_id"]) for r in feature_rows}
    if expected_ids and actual_ids != expected_ids:
        missing = len(expected_ids - actual_ids)
        extra = len(actual_ids - expected_ids)
        raise DatasetContractError(
            f"Ketidakcocokan image_id antara tabel fitur dan manifest "
            f"(hilang={missing}, berlebih={extra})."
        )

    for idx, row in enumerate(feature_rows):
        for col in REQUIRED_OPTICAL_COLUMNS:
            val = row.get(col)
            if val is None:
                raise DatasetContractError(f"Nilai None pada kolom optik '{col}' baris ke-{idx}.")
            try:
                fval = float(val)
            except (TypeError, ValueError) as exc:
                raise DatasetContractError(
                    f"Nilai non-numerik '{val}' pada kolom optik '{col}' baris ke-{idx}."
                ) from exc
            if math.isnan(fval) or math.isinf(fval):
                raise DatasetContractError(
                    f"Nilai NaN/Inf pada kolom optik '{col}' baris ke-{idx} (image_id={row.get('image_id')})."
                )
