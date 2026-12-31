# Sky-AQI Multimedia & PSD (`sky-aqi-multimedia-psd`)

**Estimasi Kualitas Udara (AQI) dan Pemetaan Profil Kabut Polusi Perkotaan Berbasis Citra Langit dan Data Cuaca**

Repositori terintegrasi Final Project dua mata kuliah Program Studi S1 Ilmu Komputer, Universitas Pertamina:
- **Komputasi Multimedia (`21307`)** — Kolom Citra (Sub-CPMK 1–6)
- **Pengantar Sains Data (`52337`)** — Final Project / UAS (Sub-CPMK 2.4 & 3.4)
- **Dosen Pengampu:** Dr. Ariana Yunita
- **Keterkaitan SDGs:** SDG 3 (Target 3.9 — Kesehatan & Polusi Udara) dan SDG 11 (Target 11.6 — Kualitas Udara Perkotaan)

---

## 1. Gambaran Singkat Proyek

Proyek ini memanfaatkan **seluruh 12.240 citra** (`199,18 MB`, resolusi asli `224 x 224 px`, 8 kota India–Nepal, *zero information loss*) dari dataset publik **Air Pollution Image Dataset from India and Nepal** (Kaggle) bersama data cuaca historis **Open-Meteo Archive API** (hanya 99 pasangan `kota + tanggal` unik yang di-cache) dan standardisasi 6 sub-indeks **ISPU PermenLHK No. 14/2020**:

1. **Jalur Komputasi Multimedia (`src/sky_aqi/multimedia/`):**
   - Audit metadata Pillow & perhitungan teknis citra (ukuran raw, rasio kompresi, bpp, ukuran cetak 300 DPI) serta perbandingan format **PNG vs. JPEG vs. WebP**.
   - Pipeline prapemrosesan citra **5 tahap wajib** berbasis `config.yaml` dengan **split sebelum augmentasi (anti-leakage)**.
   - Eksperimen **3 x 3 OFAT** (resolusi `224 / 112 / 64 px`, JPEG `Q=90 / 60 / 30`, kuantisasi `8 / 4 / 2 bit`) lengkap dengan **PSNR/SSIM sejajar dimensi** dan bukti visual artefak *banding* & *blocking*.
2. **Titik Serah Tahap 4 (`src/sky_aqi/features/` -> `outputs/features/sky_aqi_features.csv`):**
   - Ekstraksi 7 fitur optik kabut (*Dark Channel Prior*, *Laplacian variance*, saturasi/luminansi HSV, kontras Lab, energi frekuensi tinggi FFT), pengayaan cuaca Open-Meteo (`cloud_cover`, `relative_humidity_2m`, `precipitation`, `temperature_2m`), dan perhitungan ulang 6 sub-indeks ISPU Indonesia.
3. **Jalur Pengantar Sains Data (`notebooks/` & `dashboard/`):**
   - Data cleaning, pengecekan outlier IQR, EDA korelasi optik-cuaca-PM2.5.
   - Perbandingan **K-Means vs. Hierarchical Clustering**, **Regresi PM2.5/ISPU**, **Klasifikasi 4 kelas AQI**, **uji dampak kompresi JPEG Q30 terhadap akurasi PSD**, *Error Analysis* awan mendung, serta **Prototipe Dashboard Streamlit** (termasuk uji *out-of-domain* 5–10 foto langit HP Indonesia).

---

## 2. Tim & Pembagian Tanggung Jawab

| No | Nama Lengkap | NIM | Peran Utama | Folder Utama |
| -- | --- | --- | --- | --- |
| 1 | **Michael Alexander Newton** | `1052224017` | Lead Arsitektur Pipeline, Integrasi Data & Dashboard | `config.yaml`, `src/sky_aqi/data/`, `multimedia/pipeline.py`, `features/`, `dashboard/` |
| 2 | **Arif Mufti Tharsa** | `105224041` | Lead Eksperimen 3x3 Kommul, Pemodelan PSD & QC Teknis | `src/sky_aqi/multimedia/experiments.py`, `notebooks/02_modeling_psd.ipynb` |
| 3 | **Razqa** | `105224044` | Lead Bagian A Kommul (Audit & Konsep) & Cleaning/EDA PSD | `src/sky_aqi/multimedia/audit.py`, `notebooks/01_eda_cleaning.ipynb` |
| 4 | **Pradana** | `105224006` | Lead Evaluasi Format Citra, Referensi APA, SDGs & Rekomendasi | `src/sky_aqi/multimedia/format_bench.py`, `docs/`, Logbook |
| 5 | **Yosafat** | `105224015` | Lead Bagian D Kommul, Video Demo, Slide & Editor PDF Akhir | `outputs/figures/`, `README.md` QC, Slide & PDF Laporan |

Panduan kerja operasional lengkap per anggota tersedia di [`docs/TEAM_GUIDE.md`](docs/TEAM_GUIDE.md).

---

## 3. Tech Stack & Dependencies Utama

| Kategori | Teknologi / Paket Utama | Peran |
| --- | --- | --- |
| **Runtime & Env** | Python `3.10–3.13` *(disarankan 3.11/3.12)*, `.venv` + `pip` / `uv` | Isolasi environment deterministik (`seed=42`) |
| **Konfigurasi** | `PyYAML` (`config.yaml`), `pyproject.toml`, `requirements.txt` | Sentralisasi parameter & reproduktibilitas |
| **Multimedia (Kommul)** | `Pillow`, `opencv-python-headless`, `scikit-image`, `scipy` | Audit EXIF/DPI, resize, Dark Channel, Laplacian, FFT, PSNR/SSIM, PNG/JPEG/WebP |
| **Data Science (PSD)** | `numpy`, `pandas`, `scikit-learn`, `joblib` | Cleaning, outlier IQR, ISPU 14/2020, Clustering, Regresi, Klasifikasi, export model |
| **Visualisasi & Web** | `matplotlib`, `seaborn`, `jupyterlab`, `streamlit` | Grafik 300 DPI, crop artefak, notebook PSD, & prototipe Dashboard Tahap 7 |
| **Data & Open API** | Dataset Kaggle (`224x224`) + Open-Meteo Archive API (`requests`) | 600 citra + sensor polutan + cuaca historis gratis tanpa API key (local cache) |
| **Testing & Lint** | `unittest` / `pytest`, `ruff` | Uji otomatis guardrails anti-leakage, read-only raw, dimensi PSNR/SSIM & ISPU |

Rincian lengkap setiap paket, fungsi per modul, serta panduan *troubleshooting* versi Python tersedia di [`docs/TECH_STACK.md`](docs/TECH_STACK.md).

---

## 4. Struktur Repositori (Arsitektur SOLID)

```text
sky-aqi-multimedia-psd/
├── README.md                         # Panduan utama & cara menjalankan dari nol
├── AGENTS.md                         # Konteks & aturan tata kelola ketat untuk AI (anti-edit liar, no auto-commit)
├── CHANGELOG.md                      # Catatan kronologis seluruh perubahan kode, data, & dokumen tim
├── config.yaml                       # Sumber kebenaran tunggal (Single Source of Truth) semua parameter
├── requirements.txt                  # Dependensi Python (venv + pip)
├── pyproject.toml                    # Metadata package & konfigurasi linter/test
├── .gitignore                        # Mencegah file dataset besar, cache, & secret ter-commit
├── .env.example                      # Contoh env opsional untuk kredensial Kaggle CLI
│
├── docs/                             # Dokumentasi proyek yang lengkap
│   ├── ARCHITECTURE.md               # Arsitektur integrasi 7 tahap, prinsip SOLID, kontrak data & guardrails
│   ├── REQUIREMENTS.md               # Checklist pemenuhan rubrik Kommul (21307) & RPS PSD (52337)
│   ├── TECH_STACK.md                 # Rincian tech stack, fungsi tiap dependency & catatan kompatibilitas OS
│   ├── TEAM_GUIDE.md                 # Panduan tugas per anggota, alur Handoff H1-H6 & aturan Git
│   └── ai_logs/                      # Log penggunaan AI terpisah per anggota (Indikator 7.4, anti-konflik Git)
│       ├── README.md                 # Aturan pengisian & rekap AI Log
│       ├── AI_LOG_michael.md         # Log AI pribadi Michael Alexander Newton
│       ├── AI_LOG_arif.md            # Log AI pribadi Arif Mufti Tharsa
│       ├── AI_LOG_razqa.md           # Log AI pribadi Razqa
│       ├── AI_LOG_pradana.md         # Log AI pribadi Pradana
│       └── AI_LOG_yosafat.md         # Log AI pribadi Yosafat
│
├── data/                             # Zona data (raw_all bersifat READ-ONLY & di-.gitignore)
│   ├── README.md                     # Cara unduh Kaggle dataset & aturan data mentah
│   ├── raw_all/                      # [Lokal] Seluruh 12.240 citra Kaggle (199,18 MB, 8 kota)
│   ├── processed/                    # [Lokal] Keluaran split train/val/test dari pipeline
│   └── indo_oob_test/                # 5-10 foto langit HP Indonesia untuk demo out-of-domain
│
├── src/                              # Kode sumber modular berprinsip SOLID
│   ├── README.md                     # Penjelasan desain SOLID & antarmuka modul
│   └── sky_aqi/
│       ├── config.py                 # [SRP] Typed loader & validator untuk config.yaml
│       ├── guardrails.py             # [Safety] Pengaman anti-leakage, read-only raw, dimensi PSNR/SSIM, & skema CSV
│       ├── interfaces.py             # [ISP/DIP] Protocol & ABC (ImageStage, PerturbationStrategy, WeatherProvider, dll.)
│       ├── cli.py                    # CLI terpadu untuk semua tahap pipeline & eksperimen
│       ├── data/                     # Kurasi 600 citra & stratified split pra-augmentasi
│       ├── multimedia/               # Bagian A (audit & format), Bagian B (5 tahap pipeline), Bagian C (uji 3x3)
│       └── features/                 # Titik Serah Tahap 4 (7 fitur optik, Open-Meteo cache, 6 sub-indeks ISPU)
│
├── notebooks/                        # Analisis Pengantar Sains Data (PSD)
│   ├── README.md                     # Urutan eksekusi notebook & standar grafik 300 DPI
│   ├── 01_eda_cleaning.ipynb         # Data cleaning, outlier IQR & 4 visualisasi EDA (Razqa)
│   └── 02_modeling_psd.ipynb         # Clustering, Regresi, Klasifikasi, Uji JPEG Q30 & Error Analysis (Arif)
│
├── dashboard/                        # Prototipe Tahap 7 (Upload Foto Langit -> Estimasi AQI/ISPU)
│   ├── README.md                     # Cara menjalankan & menguji dashboard
│   └── app.py                        # Aplikasi Streamlit (UI enterprise bersih)
│
├── outputs/                          # Hasil eksperimen, fitur, grafik 300 DPI, log, & model
│   ├── README.md                     # Konvensi penamaan luaran
│   ├── features/                     # sky_aqi_features.csv & sky_aqi_features_q30.csv
│   ├── tables/                       # Tabel CSV hasil audit, format, uji 3x3, & metrik PSD
│   ├── figures/                      # Grafik PNG 300 DPI & crop artefak banding/blocking
│   ├── logs/                         # pipeline_benchmark.json (MB & detik per tahap)
│   └── models/                       # model_aqi.joblib
│
└── tests/                            # Unit test otomatis untuk memverifikasi guardrails & kalkulator ISPU
    └── test_guardrails_and_ispu.py
```

---

## 5. Pengaman Otomatis (Guardrails — Pencegahan Kesalahan Fatal)

Kode di `src/sky_aqi/guardrails.py` **secara aktif memblokir kesalahan metodologi** dengan melempar *exception* sebelum hasil yang salah tercipta:

| Guardrail | Apa yang Dicegah | Mekanisme di Kode |
| --- | --- | --- |
| **Anti-Leakage Split** | Augmentasi pada `val`/`test` atau duplikasi `image_id` lintas split | `assert_no_split_leakage()` & `assert_augmentation_allowed(split)` |
| **Proteksi Data Mentah** | Penimpaan/penghapusan file di dalam `data/raw_all/` | `assert_not_in_raw_dir(target_path, raw_dir)` |
| **Penyelarasan PSNR/SSIM** | Menghitung PSNR/SSIM antara citra `64x64` vs `224x224` tanpa upscale sejajar | `assert_aligned_image_dimensions(ref, test)` |
| **Kontrak Titik Serah CSV** | Mengirim `sky_aqi_features.csv` dengan nilai `NaN` di fitur optik atau jumlah baris salah | `validate_feature_table_contract(df, manifest_df)` |
| **Validasi Konfigurasi** | Rasio split tidak = `1.0`, JPEG Q di luar `1..100`, atau `seed` hilang | `ProjectConfig.from_yaml()` memvalidasi seluruh field saat startup |

---

## 6. Panduan Instalasi & Menjalankan dari Nol (Reproducibility)

### 6.1 Siapkan Virtual Environment (Wajib `.venv`, jangan `pip install` global)

```bash
# 1. Masuk ke folder repositori
cd sky-aqi-multimedia-psd

# 2. Buat virtual environment (disarankan Python 3.10 - 3.13)
python3 -m venv .venv

# 3. Aktifkan virtual environment
# macOS / Linux:
source .venv/bin/activate
# Windows (PowerShell):
# .venv\Scripts\Activate.ps1

# 4. Instal dependensi & paket lokal secara editable
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e .
```

### 6.2 Jalankan Unit Test Verifikasi (Tanpa Perlu Dataset Dulu)

```bash
PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v
```

### 6.3 Unduh Dataset Publik Kaggle

1. Unduh dataset **Air Pollution Image Dataset from India and Nepal** dari:
   `https://www.kaggle.com/datasets/adarshrouniyar/air-pollution-image-dataset-from-india-and-nepal`
2. Ekstrak folder `Country_wise_Dataset/` ke lokasi lokal sementara (misalnya `data/kaggle_source/` — sudah di-`.gitignore`).
3. Ikuti urutan perintah CLI di bawah ini.

### 6.4 Urutan Perintah CLI End-to-End

```bash
# 1. Validasi config.yaml & cek kesiapan folder
python -m sky_aqi.cli check-config --config config.yaml

# 2. Kurasi seluruh 12.240 citra valid + split anti-leakage 70/15/15 (Michael)
python -m sky_aqi.cli curate --config config.yaml --source-dir data/kaggle_source/Combined_Dataset/IND_and_NEP

# 3. Audit metadata Pillow & hitungan Bagian A (Razqa)
python -m sky_aqi.cli audit --config config.yaml

# 4. Benchmark perbandingan 3 format PNG / JPEG / WebP (Pradana)
python -m sky_aqi.cli bench-formats --config config.yaml

# 5. Jalankan Pipeline Citra 5 Tahap Wajib + catat log MB & waktu (Michael)
python -m sky_aqi.cli run-pipeline --config config.yaml

# 6. Jalankan Eksperimen 3x3 OFAT (224/112/64 px, JPEG Q, bit) + crop artefak (Arif)
python -m sky_aqi.cli run-experiments --config config.yaml

# 7. Ekstraksi 7 Fitur Optik + Open-Meteo + 6 Sub-Indeks ISPU -> Titik Serah M2 (Michael)
python -m sky_aqi.cli extract-features --config config.yaml

# 8. Jalankan Dashboard Interaktif Estimasi AQI (Tahap 7)
streamlit run dashboard/app.py
```

---

## 7. Dokumentasi Lanjutan

- Konteks instan & aturan ketat tata kelola AI (no auto-commit, analisis perubahan wajib): [`AGENTS.md`](AGENTS.md)
- Riwayat perubahan repositori tim: [`CHANGELOG.md`](CHANGELOG.md)
- Rincian Tech Stack, fungsi setiap library & troubleshooting environment: [`docs/TECH_STACK.md`](docs/TECH_STACK.md)
- Arsitektur SOLID, diagram integrasi 7 tahap, & skema `sky_aqi_features.csv`: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- Kebutuhan & checklist lengkap rubrik Kommul + RPS PSD: [`docs/REQUIREMENTS.md`](docs/REQUIREMENTS.md)
- Panduan kerja 5 anggota, alur Handoff `H1–H6`, aturan Git & Logbook: [`docs/TEAM_GUIDE.md`](docs/TEAM_GUIDE.md)
- Log penggunaan AI terpisah per anggota (Indikator 7.4 Kommul): [`docs/ai_logs/README.md`](docs/ai_logs/README.md)
