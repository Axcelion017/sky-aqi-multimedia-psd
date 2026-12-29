# Changelog — `sky-aqi-multimedia-psd`

Seluruh perubahan bermakna pada kode, konfigurasi, data manifest, eksperimen, notebook, dan dokumentasi dicatat secara kronologis di berkas ini (mengikuti format *Keep a Changelog*).

> **Aturan:** Setiap anggota (atau AI yang membantu) wajib menambahkan ringkasan perubahan yang dilakukan pada bagian `[Unreleased]` sebelum melakukan `git commit`.

---

## [Unreleased]

### Added
- **Kurasi 600 Citra & Manifest Induk (`M-02` & `M-03` — Michael):** Menjalankan `sky_aqi.cli curate` dari `Combined_Dataset/IND_and_NEP` + `IND_and_Nep_AQI_Dataset.csv` menghasilkan 600 citra seimbang (`150 x 4 kelas`: Good, Moderate, Unhealthy, Severe) di `data/raw_600/` dan `data/dataset_manifest.csv` (`600/600` memiliki `datetime_iso` dan `pm25_ugm3`; split bebas *group leakage*: `train=405`, `val=92`, `test=103`).

### Changed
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
