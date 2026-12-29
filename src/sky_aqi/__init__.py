"""Sky-AQI Multimedia & Data Science Package (Kommul 21307 & PSD 52337).

Dirancang dengan prinsip SOLID dan guardrails otomatis untuk mencegah:
- data leakage (augmentasi sebelum split atau irisan train/val/test),
- modifikasi tidak sengaja pada folder data mentah (data/raw_600/),
- kesalahan perhitungan PSNR/SSIM pada dimensi citra tidak sejajar,
- kegagalan kontrak skema Titik Serah sky_aqi_features.csv.
"""

__version__ = "0.1.0"
