"""Modular 5-stage image preprocessing stages (OCP & LSP — PIC: Michael).

Setiap tahap mengimplementasikan protokol :class:`sky_aqi.interfaces.ImageStage`
sehingga mudah diuji satuan, diganti, atau ditambah tanpa mengubah ``PipelineRunner``.
"""

from __future__ import annotations

import random

from sky_aqi.config import AugmentationConfig
from sky_aqi.guardrails import assert_augmentation_allowed
from sky_aqi.interfaces import ImageRecord


class ExifOrientRGBStage:
    """Tahap 1 Wajib: Validasi baca citra, koreksi orientasi EXIF, dan paksa RGB 3-kanal."""

    @property
    def name(self) -> str:
        return "stage_1_exif_orient_rgb"

    def process(self, record: ImageRecord) -> ImageRecord:
        import numpy as np
        from PIL import Image, ImageOps

        with Image.open(record.source_path) as im:
            oriented = ImageOps.exif_transpose(im).convert("RGB")
            arr = np.asarray(oriented, dtype=np.uint8)

        record.image_rgb = arr
        record.metadata["orig_shape"] = tuple(arr.shape)
        return record


class ResizeStage:
    """Tahap 3 Wajib: Resize terkendali berdasarkan ``config.yaml`` (baseline 224x224)."""

    def __init__(self, target_size: tuple[int, int], interpolation: str = "bicubic") -> None:
        self._target_size = target_size
        self._interpolation = interpolation.lower()

    @property
    def name(self) -> str:
        return f"stage_3_resize_{self._target_size[0]}x{self._target_size[1]}"

    def process(self, record: ImageRecord) -> ImageRecord:
        import numpy as np
        from PIL import Image

        interp_map = {
            "bicubic": Image.Resampling.BICUBIC,
            "bilinear": Image.Resampling.BILINEAR,
            "lanczos": Image.Resampling.LANCZOS,
            "nearest": Image.Resampling.NEAREST,
        }
        resample = interp_map.get(self._interpolation, Image.Resampling.BICUBIC)
        pil_img = Image.fromarray(record.image_rgb)
        if pil_img.size != self._target_size:
            pil_img = pil_img.resize(self._target_size, resample=resample)
        record.image_rgb = np.asarray(pil_img, dtype=np.uint8)
        return record


class ColorAndTrainAugmentStage:
    """Tahap 4 Wajib: Validasi ruang warna + augmentasi ringan KHUSUS split ``train``."""

    def __init__(self, aug_cfg: AugmentationConfig, seed: int) -> None:
        self._cfg = aug_cfg
        self._rng = random.Random(seed)

    @property
    def name(self) -> str:
        return "stage_4_color_and_train_augment"

    def process(self, record: ImageRecord) -> ImageRecord:
        import numpy as np

        if record.split != "train":
            record.metadata["augmented"] = False
            return record

        # Guardrail keras: pastikan split benar-benar 'train' sebelum augmentasi dijalankan
        assert_augmentation_allowed(record.split)

        arr = record.image_rgb.copy()
        augmented = False

        if self._rng.random() < self._cfg.horizontal_flip_prob:
            arr = np.ascontiguousarray(arr[:, ::-1, :])
            augmented = True

        delta = self._cfg.brightness_jitter_delta
        if delta > 0:
            factor = 1.0 + self._rng.uniform(-delta, delta)
            arr = np.clip(arr.astype(np.float32) * factor, 0, 255).astype(np.uint8)
            augmented = True

        record.image_rgb = arr
        record.metadata["augmented"] = augmented
        return record


class NormalizeStage:
    """Tahap 5 Wajib: Verifikasi normalisasi [0, 1] float32 (sambil simpan preview uint8)."""

    def __init__(self, norm_range: tuple[float, float] = (0.0, 1.0)) -> None:
        self._low, self._high = norm_range

    @property
    def name(self) -> str:
        return "stage_5_normalize_0_1"

    def process(self, record: ImageRecord) -> ImageRecord:
        import numpy as np

        scaled = record.image_rgb.astype(np.float32) / 255.0
        scaled = scaled * (self._high - self._low) + self._low
        record.metadata["norm_min"] = float(scaled.min())
        record.metadata["norm_max"] = float(scaled.max())
        record.metadata["normalized_preview_shape"] = tuple(scaled.shape)
        return record
