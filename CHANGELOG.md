# Changelog — `sky-aqi-multimedia-psd`

Seluruh perubahan bermakna pada kode, konfigurasi, data manifest, eksperimen, notebook, dan dokumentasi dicatat secara kronologis di berkas ini (mengikuti format *Keep a Changelog*).

> **Aturan:** Setiap anggota (atau AI yang membantu) wajib menambahkan ringkasan perubahan yang dilakukan pada bagian `[Unreleased]` sebelum melakukan `git commit`.

---

## [Unreleased]

### Added
- **Kurasi 600 Citra & Manifest Induk (`M-02` & `M-03` — Michael):** Menjalankan `sky_aqi.cli curate` dari `Combined_Dataset/IND_and_NEP` + `IND_and_Nep_AQI_Dataset.csv` menghasilkan 600 citra seimbang (`150 x 4 kelas`: Good, Moderate, Unhealthy, Severe) di `data/raw_600/` dan `data/dataset_manifest.csv` (`600/600` memiliki `datetime_iso` dan `pm25_ugm3`; split bebas *group leakage*: `train=405`, `val=92`, `test=103`).

### Changed
- **Pembaruan Status Progres (1 Jan 2027):** Memperbarui status pencapaian `M-02`, `M-03`, dan Handoff `H1` (`12.240` citra penuh + split bebas *group leakage* + kode pipeline SOLID & `8/8` unit test) di `docs/REQUIREMENTS.md`, `docs/TEAM_GUIDE.md`, serta Google Docs (Tab 1, Tab 3, Tab 5 WBS, Tab 6, dan Tab 8 Logbook).
- **Upgrade ke Dataset Penuh 12.240 Citra (Zero Information Loss — 31 Des 2026):** Mengubah konfigurasi (`config.yaml`: `use_full_dataset: true`, `raw_dir: data/raw_all`), `curator.py` (mempertahankan kolom `aqi_class_6` & `aqi_class_4`), `weather.py` (cache Open-Meteo per `kota|tanggal` -> hanya **99** panggilan API unik untuk 12.240 baris), dan `notebooks/02_modeling_psd.ipynb` (`class_weight="balanced"`). Hasil verifikasi: **12.240 citra valid (`199,18 MB`)**, split bebas *group leakage* **`train=8.431 / val=1.811 / test=1.998`**, `12.240/12.240` lengkap `datetime_iso` & `pm25_ugm3`.
- **Sinkronisasi Brief Resmi Final Project PSD (`52337` — 31 Des 2026):** Memperbarui `docs/REQUIREMENTS.md`, `AGENTS.md`, serta Google Doc Tab 1, Tab 4, Tab 7, dan Tab 9 sesuai brief resmi Dr. Ariana Yunita (Catatan Khusus data multimedia, jadwal konsultasi Pekan 14–15 & presentasi Pekan 16, rumus nilai `Σ(bobot × skor ÷ 4) × 100` dengan batas lulus Sub-CPMK >= 60, serta penambahan **Bagian 6: Penutup Laporan** berisi kontribusi anggota, pernyataan AI, dan tautan dataset & kode).
- **`config.yaml`:** Menyelaraskan 8 koordinat `city_coordinates` Open-Meteo agar cocok 100% dengan string `Location` eksak pada `IND_and_Nep_AQI_Dataset.csv` (`ITO, Delhi`, `Bengaluru`, `Mumbai`, `Tamil Nadu`, `Knowledge park, Greater Noida`, `New Ind Town, Faridabad`, `Dimapur, Nagaland`, `Biratnagar, Nepal`).
- **`src/sky_aqi/data/curator.py`:** Menambahkan parser `_parse_datetime_iso()` untuk kolom `Year, Month, Day, Hour` dan auto-discovery `IND_and_Nep_AQI_Dataset.csv`.

### Fixed
- **`src/sky_aqi/data/splitter.py` & `tests/test_guardrails_and_ispu.py`:** Memperbaiki algoritma `StratifiedAntiLeakageSplitter` menjadi *largest-group-first relative-deficit bin-packing* agar grup lokasi-jam berukuran besar tidak membuat kelas tertentu (`Moderate`) kosong di split `test`; terverifikasi seimbang untuk keempat kelas (Good `103/23/24`, Moderate `98/25/27`, Unhealthy `104/23/23`, Severe `100/21/29`) dengan 0 *group leakage*.

---

## [0.1.0] — 2026-12-29

### Added
- **Inisiasi Struktur Proyek SOLID:** Package `src/sky_aqi/` (`config.py`, `guardrails.py`, `interfaces.py`, `cli.py`, `data/`, `multimedia/`, `features/`).
- **Konfigurasi & Lingkungan:** `config.yaml` terpusat (`seed=42`, split `70/15/15`, OFAT `224/112/64 px`, JPEG Q `90/60/30`, bit `8/4/2`), `requirements.txt`, `pyproject.toml`, `.gitignore`, `.env.example`.
- **Guardrails Aktif & Unit Test:** `AntiLeakageError`, `ReadOnlyDataError`, `DimensionMismatchError`, `DatasetContractError`, `ConfigValidationError`, kalkulator 6 sub-indeks ISPU PermenLHK No. 14/2020, serta `tests/test_guardrails_and_ispu.py` (8/8 test PASS).
- **Starter PSD & Dashboard:** `notebooks/01_eda_cleaning.ipynb`, `notebooks/02_modeling_psd.ipynb`, dan `dashboard/app.py` (Streamlit).
- **Dokumentasi Lengkap & AI Governance:** `README.md`, `AGENTS.md`, `CHANGELOG.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/TECH_STACK.md`, `docs/TEAM_GUIDE.md`, panduan per folder (`README.md`), serta log penggunaan AI terpisah per anggota (`docs/ai_logs/AI_LOG_*.md`).
