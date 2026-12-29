# Changelog — `sky-aqi-multimedia-psd`

Seluruh perubahan bermakna pada kode, konfigurasi, data manifest, eksperimen, notebook, dan dokumentasi dicatat secara kronologis di berkas ini (mengikuti format *Keep a Changelog*).

> **Aturan:** Setiap anggota (atau AI yang membantu) wajib menambahkan ringkasan perubahan yang dilakukan pada bagian `[Unreleased]` sebelum melakukan `git commit`.

---

## [Unreleased]

### Added
- *(Isi di sini saat menambahkan fitur, eksperimen, grafik, atau notebook baru)*

### Changed
- *(Isi di sini saat memperbarui parameter `config.yaml`, pipeline, atau dokumentasi)*

### Fixed
- *(Isi di sini saat memperbaiki bug kode atau ketidaksesuaian angka)*

---

## [0.1.0] — 2026-12-29

### Added
- **Inisiasi Struktur Proyek SOLID:** Package `src/sky_aqi/` (`config.py`, `guardrails.py`, `interfaces.py`, `cli.py`, `data/`, `multimedia/`, `features/`).
- **Konfigurasi & Lingkungan:** `config.yaml` terpusat (`seed=42`, split `70/15/15`, OFAT `224/112/64 px`, JPEG Q `90/60/30`, bit `8/4/2`), `requirements.txt`, `pyproject.toml`, `.gitignore`, `.env.example`.
- **Guardrails Aktif & Unit Test:** `AntiLeakageError`, `ReadOnlyDataError`, `DimensionMismatchError`, `DatasetContractError`, `ConfigValidationError`, kalkulator 6 sub-indeks ISPU PermenLHK No. 14/2020, serta `tests/test_guardrails_and_ispu.py` (8/8 test PASS).
- **Starter PSD & Dashboard:** `notebooks/01_eda_cleaning.ipynb`, `notebooks/02_modeling_psd.ipynb`, dan `dashboard/app.py` (Streamlit).
- **Dokumentasi Lengkap & AI Governance:** `README.md`, `AGENTS.md`, `CHANGELOG.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/TECH_STACK.md`, `docs/TEAM_GUIDE.md`, panduan per folder (`README.md`), serta log penggunaan AI terpisah per anggota (`docs/ai_logs/AI_LOG_*.md`).
