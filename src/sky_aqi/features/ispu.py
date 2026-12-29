"""Standardisasi 6 sub-indeks ISPU sesuai PermenLHK No. 14/2020 (SRP — pure Python).

Catatan transparan: PermenLHK No. 14/2020 memiliki 7 parameter (PM10, PM2.5, SO2, CO,
O3, NO2, HC). Parameter Hidrokarbon (HC) tidak tersedia terbuka pada dataset publik
Kaggle maupun API kualitas udara umum, sehingga dihitung 6 sub-indeks yang tersedia.
"""

from __future__ import annotations

from dataclasses import dataclass

# Batas konsentrasi (µg/m³) pada titik ISPU: 0, 50, 100, 200, 300, 500
ISPU_INDEX_POINTS: tuple[float, ...] = (0.0, 50.0, 100.0, 200.0, 300.0, 500.0)

ISPU_BREAKPOINTS_UGM3: dict[str, tuple[float, ...]] = {
    "PM10": (0.0, 50.0, 150.0, 350.0, 420.0, 500.0),
    "PM2.5": (0.0, 15.5, 55.4, 150.4, 250.4, 500.0),
    "SO2": (0.0, 52.0, 180.0, 400.0, 800.0, 1200.0),
    "CO": (0.0, 4000.0, 8000.0, 15000.0, 30000.0, 45000.0),
    "O3": (0.0, 120.0, 235.0, 400.0, 800.0, 1000.0),
    "NO2": (0.0, 80.0, 200.0, 1130.0, 2260.0, 3000.0),
}


@dataclass(frozen=True)
class ISPUResult:
    sub_indices: dict[str, float | None]
    ispu_max: float | None
    category: str
    critical_parameter: str


def compute_sub_index(parameter: str, concentration_ugm3: float | None) -> float | None:
    """Hitung sub-indeks ISPU satu parameter dengan interpolasi linear PermenLHK 14/2020."""
    if concentration_ugm3 is None:
        return None
    x = float(concentration_ugm3)
    if x < 0:
        return None

    key = parameter.upper()
    if key not in ISPU_BREAKPOINTS_UGM3:
        raise KeyError(f"Parameter ISPU tidak dikenal: '{parameter}'")

    xb_list = ISPU_BREAKPOINTS_UGM3[key]
    for i in range(len(xb_list) - 1):
        xb, xa = xb_list[i], xb_list[i + 1]
        ib, ia = ISPU_INDEX_POINTS[i], ISPU_INDEX_POINTS[i + 1]
        if xb <= x <= xa:
            return round(((ia - ib) / (xa - xb)) * (x - xb) + ib, 2)

    # Ekstrapolasi linear di atas batas atas (ISPU > 500 untuk kejadian polusi ekstrem)
    xb, xa = xb_list[-2], xb_list[-1]
    ib, ia = ISPU_INDEX_POINTS[-2], ISPU_INDEX_POINTS[-1]
    return round(((ia - ib) / (xa - xb)) * (x - xb) + ib, 2)


def classify_ispu(ispu_value: float | None) -> str:
    """Petakan nilai ISPU numerik ke 5 kategori resmi PermenLHK No. 14/2020."""
    if ispu_value is None:
        return "Tidak Tersedia"
    if ispu_value <= 50.0:
        return "Baik"
    if ispu_value <= 100.0:
        return "Sedang"
    if ispu_value <= 200.0:
        return "Tidak Sehat"
    if ispu_value <= 300.0:
        return "Sangat Tidak Sehat"
    return "Berbahaya"


def calculate_ispu_from_pollutants(pollutants_ugm3: dict[str, float | None]) -> ISPUResult:
    """Hitung 6 sub-indeks ISPU, nilai maksimum (ISPU final), kategori & parameter kritis."""
    subs: dict[str, float | None] = {}
    for param in ISPU_BREAKPOINTS_UGM3:
        subs[param] = compute_sub_index(param, pollutants_ugm3.get(param))

    valid = {k: v for k, v in subs.items() if v is not None}
    if not valid:
        return ISPUResult(
            sub_indices=subs,
            ispu_max=None,
            category="Tidak Tersedia",
            critical_parameter="None",
        )

    crit_param = max(valid, key=lambda k: valid[k])
    max_val = valid[crit_param]
    return ISPUResult(
        sub_indices=subs,
        ispu_max=max_val,
        category=classify_ispu(max_val),
        critical_parameter=crit_param,
    )
