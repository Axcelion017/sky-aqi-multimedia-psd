"""Mengubah sub-indeks CPCB (India) kembali menjadi konsentrasi µg/m³.

Kenapa perlu: portal CPCB menampilkan skor 0-500 per polutan, bukan konsentrasi. Di manifest,
35 dari 115 sesi (semuanya India) punya PM2.5 > PM10. Itu mustahil untuk konsentrasi karena PM2.5
adalah bagian dari PM10. Sesudah dikonversi balik, pelanggarannya menjadi 0 sesi.
Data Biratnagar (Nepal) berasal dari Tomorrow.io dan sudah berupa µg/m³.
"""

from __future__ import annotations

# Titik batas National Air Quality Index India (rata-rata 24 jam).
# Titik terakhir (indeks 500) tidak punya batas atas resmi, jadi nilainya perkiraan.
INDEX_POINTS = (0.0, 50.0, 100.0, 200.0, 300.0, 400.0, 500.0)
CONCENTRATION_POINTS = {
    "PM2.5": (0.0, 30.0, 60.0, 90.0, 120.0, 250.0, 380.0),
    "PM10": (0.0, 50.0, 100.0, 250.0, 350.0, 430.0, 510.0),
}


def subindex_to_ugm3(parameter: str, sub_index: float) -> float:
    """Interpolasi linear dari skor indeks ke konsentrasi, kebalikan rumus sub-indeks."""
    concentrations = CONCENTRATION_POINTS[parameter]
    x = min(max(float(sub_index), 0.0), INDEX_POINTS[-1])
    for i in range(1, len(INDEX_POINTS)):
        if x <= INDEX_POINTS[i]:
            share = (x - INDEX_POINTS[i - 1]) / (INDEX_POINTS[i] - INDEX_POINTS[i - 1])
            return concentrations[i - 1] + share * (concentrations[i] - concentrations[i - 1])
    return concentrations[-1]


def to_ugm3(parameter: str, value: float, city: str) -> float:
    """Konversi hanya untuk kota India. Nepal dikembalikan apa adanya."""
    return float(value) if "Nepal" in city else subindex_to_ugm3(parameter, value)
