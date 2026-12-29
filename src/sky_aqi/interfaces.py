"""SOLID Protocol interfaces and core domain records (ISP & DIP).

Antarmuka dibuat kecil dan spesifik agar setiap modul hanya bergantung pada
abstraksi yang benar-benar dibutuhkannya.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol, runtime_checkable


@dataclass
class ImageRecord:
    """Kontrak data yang mengalir antar-tahap Pipeline Citra 5 Tahap (LSP)."""

    image_id: str
    split: str
    aqi_class_4: str
    source_path: Path
    image_rgb: Any  # numpy.ndarray uint8 (H, W, 3) atau float32 setelah Tahap 5
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class StageMetrics:
    """Catatan operasional wajib Kommul: jumlah file, ukuran MB & waktu eksekusi."""

    stage_name: str
    processed_count: int
    elapsed_seconds: float
    input_bytes: int
    output_bytes: int


@runtime_checkable
class ImageStage(Protocol):
    """Abstraksi satu tahap prapemrosesan citra (Open/Closed & Liskov)."""

    @property
    def name(self) -> str: ...

    def process(self, record: ImageRecord) -> ImageRecord: ...


@runtime_checkable
class PerturbationStrategy(Protocol):
    """Abstraksi satu level degradasi pada Eksperimen 3x3 OFAT (Bagian C)."""

    @property
    def parameter_name(self) -> str: ...

    @property
    def level_label(self) -> str: ...

    def apply(self, image_rgb: Any) -> tuple[Any, int]:
        """Terapkan degradasi dan kembalikan ``(aligned_rgb_uint8, encoded_size_bytes)``."""
        ...


@runtime_checkable
class OpticalFeatureExtractor(Protocol):
    """Abstraksi ekstraktor fitur optik kabut dari citra RGB uint8."""

    def extract(self, image_rgb: Any) -> dict[str, float]: ...


@runtime_checkable
class WeatherProvider(Protocol):
    """Abstraksi penyedia data cuaca historis (memudahkan mock pada unit test — DIP)."""

    def get_hourly_weather(self, city: str, datetime_iso: str) -> dict[str, float | None]: ...
