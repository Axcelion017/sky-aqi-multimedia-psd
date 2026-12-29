# Folder `src/` — Package Python Berarsitektur SOLID (`sky_aqi`)

**Lead Arsitektur:** Michael Alexander Newton | **Lead Eksperimen & QC:** Arif Mufti Tharsa

Seluruh logika produksi berada di `src/sky_aqi/` dan dibagi berdasarkan **Single Responsibility Principle (SRP)**:

| Modul | Tanggung Jawab Tunggal (SRP) | Prinsip SOLID Utama | PIC |
| --- | --- | --- | --- |
| `config.py` | Memuat & memvalidasi `config.yaml` ke *frozen dataclass* bertipe ketat. | SRP, DIP | Michael |
| `guardrails.py` | Pengaman runtime: anti-leakage split, read-only `raw_600`, dimensi PSNR/SSIM sejajar, kontrak CSV fitur. | SRP, Safety | Michael & Arif |
| `interfaces.py` | Kontrak `Protocol` kecil (`ImageStage`, `PerturbationStrategy`, `OpticalFeatureExtractor`, `WeatherProvider`). | ISP, DIP | Michael |
| `data/curator.py` | Kurasi 600 citra (4 kelas x 150, `seed=42`) & pembuatan `dataset_manifest.csv`. | SRP | Michael |
| `data/splitter.py` | Stratified split `70/15/15` SEBELUM augmentasi (group-aware) + verifikasi 0 overlap. | SRP | Michael |
| `multimedia/audit.py` | Bagian A Kommul: audit metadata Pillow, ukuran raw, rasio kompresi, `bpp`, & cetak `300 DPI`. | SRP | Razqa |
| `multimedia/format_bench.py` | Bagian A.4 Kommul: benchmark 3 format (PNG, JPEG, WebP) pada 4 aspek wajib. | SRP | Pradana |
| `multimedia/stages.py` | Implementasi modular 5 Tahap Wajib Pipeline (`ExifOrientStage`, `ResizeStage`, `ColorAugmentStage`, `NormalizeStage`). | OCP, LSP | Michael |
| `multimedia/pipeline.py` | Orkestrator pipeline 5 tahap + pencatatan otomatis MB & waktu ke `pipeline_benchmark.json`. | DIP | Michael |
| `multimedia/experiments.py` | Bagian C Kommul: strategi eksperimen 3x3 OFAT (`Resolution`, `JpegQuality`, `BitDepth`), PSNR/SSIM sejajar & panel crop artefak. | OCP, LSP, DIP | Arif |
| `features/optical.py` | Ekstraksi 7 fitur optik kabut (Dark Channel Prior, Laplacian, HSV, Lab, FFT) + `haze_contrast_ratio`. | SRP, OCP | Michael |
| `features/weather.py` | Klien Open-Meteo Archive API + local JSON cache (`OpenMeteoWeatherProvider` & `NullWeatherProvider`). | DIP | Michael |
| `features/ispu.py` | Kalkulator resmi 6 sub-indeks ISPU PermenLHK No. 14/2020 (`PM2.5, PM10, SO2, CO, O3, NO2`). | SRP | Michael |
| `features/builder.py` | Perakitan `sky_aqi_features.csv` & `sky_aqi_features_q30.csv` + validasi kontrak Titik Serah M2. | DIP | Michael |
| `cli.py` | Satu pintu CLI (`python -m sky_aqi.cli <subcommand>`). | SRP | Semua |

## Cara Menambah Tahap atau Strategi Baru (Open/Closed)
- Ingin menambah eksperimen baru (mis. WebP Q=50)? Buat kelas baru di `multimedia/experiments.py` yang mengimplementasikan `PerturbationStrategy` (`name`, `parameter_name`, `level_label`, `apply(image_rgb)`), lalu daftarkan pada daftar strategi tanpa mengubah `OFATExperimentRunner`.
