# AI Usage Log — Michael Alexander Newton

- **Nama Lengkap:** Michael Alexander Newton
- **NIM:** `1052224017`
- **Peran Utama:** Lead Arsitektur Pipeline, Integrasi Data (Titik Serah M2) & Dashboard
- **Mata Kuliah:** Komputasi Multimedia (`21307`) & Pengantar Sains Data (`52337`)

---

## Catatan Penggunaan AI

| No | Tanggal | Alat AI | Tahap / Bagian (A/B/C/D/PSD) | Tujuan & Ringkasan Prompt | Output AI yang Digunakan | Verifikasi & Modifikasi Pribadi (Wajib) | Bukti (Commit / Berkas) |
| -- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 29 Des 2026 | Antigravity (Gemini) | Perencanaan, Arsitektur & Inisiasi Repo | Pembandingan topik proyek, penyelarasan rubrik Kommul & RPS PSD 52337, penyusunan kerangka laporan, serta inisiasi struktur repo SOLID + guardrails. | Kerangka dokumen perencanaan/laporan (Google Docs), struktur package `src/sky_aqi/`, `config.yaml`, & unit test guardrails. | Memverifikasi seluruh perhitungan teknis 224x224, batas breakpoint ISPU PermenLHK No. 14/2020, menjalankan 8/8 unit test (`unittest`), & memeriksa kesesuaian pembagian tugas tim. | `config.yaml`, `src/sky_aqi/`, `tests/test_guardrails_and_ispu.py` |
| 2 | 29 Des 2026 | Antigravity (Gemini) | Bagian B / Task M-02 & M-03 (Kurasi 600 Citra & Split Anti-Leakage) | Inspeksi struktur asli arsip Kaggle (`12.240` citra & `IND_and_Nep_AQI_Dataset.csv`), penyesuaian 8 koordinat kota `config.yaml`, parser `Year/Month/Day/Hour` di `curator.py`, dan perbaikan bug ketidakseimbangan split grup di `splitter.py`. | Pembaruan `config.yaml`, `curator.py`, algoritma *relative-deficit bin-packing* di `splitter.py`, dan eksekusi `curate` menghasilkan `data/raw_600/` + `data/dataset_manifest.csv`. | Memverifikasi langsung jumlah file aktual (`600`), kelengkapan `datetime_iso` & `pm25_ugm3` (`600/600`), keseimbangan 4 kelas di `train/val/test` (`405/92/103`, 0 *group leakage*), `check-config` OK, serta `8/8` unit test PASS di `.venv` Python 3.12.13. | `config.yaml`, `src/sky_aqi/data/curator.py`, `src/sky_aqi/data/splitter.py`, `data/dataset_manifest.csv`, `tests/test_guardrails_and_ispu.py` |
| 3 | 31 Des 2026 | Antigravity (Gemini) | PSD / Sinkronisasi Brief Resmi Dosen | Menyelaraskan seluruh dokumen perencanaan & draf laporan PSD (Google Docs Tab 1, 4, 7, 9 + `docs/REQUIREMENTS.md` & `AGENTS.md`) terhadap brief resmi Final Project PSD `52337` dari Dr. Ariana Yunita. | Pembaruan rubrik resmi, jadwal konsultasi Pekan 14–15, rumus penilaian & batas lulus Sub-CPMK >= 60, serta penambahan Bagian 6 Penutup Laporan (kontribusi anggota, pernyataan AI, tautan dataset & kode). | Memeriksa langsung kecocokan tiap poin brief resmi PSD dengan Tab 4, Tab 7, Tab 9, dan `docs/REQUIREMENTS.md` serta memastikan parameter dataset & JPEG Q konsisten dengan `config.yaml`. | `docs/REQUIREMENTS.md`, `AGENTS.md`, `CHANGELOG.md`, Google Doc Tab 1/4/7/9 |
| 4 | 31 Des 2026 | Antigravity (Gemini) | Bagian B & PSD / Upgrade Dataset Penuh 12.240 Citra | Memperkuat argumen ilmiah dengan memakai seluruh 12.240 citra Kaggle (tanpa membuang data), menambahkan cache harian Open-Meteo, serta `class_weight="balanced"` pada pemodelan PSD. | Pembaruan `config.yaml`, `config.py`, `curator.py`, `builder.py`, `weather.py`, `02_modeling_psd.ipynb`, dan sinkronisasi seluruh dokumen repo & Google Docs. | Memverifikasi langsung `12.240` file aktual (`199,18 MB`) di `data/raw_all/`, `12.240/12.240` kelengkapan `datetime_iso` & `pm25_ugm3`, 99 pasangan `(kota, tanggal)` unik Open-Meteo, split bebas *group leakage* (`8.431/1.811/1.998`), serta `8/8` unit test PASS. | `config.yaml`, `src/sky_aqi/data/curator.py`, `src/sky_aqi/features/weather.py`, `data/dataset_manifest.csv`, `notebooks/02_modeling_psd.ipynb` |
| 5 | [Tanggal] | [Nama AI] | [Mis. Bagian B / Pipeline 5 Tahap] | [Ringkasan bantuan yg diminta] | [Bagian kode/ide yang dipakai] | [Apa yang diperiksa, diuji, & dimodifikasi sendiri] | [Link commit / file] |

---

## Pernyataan Tanggung Jawab Pribadi

Saya menyatakan bahwa seluruh kode, perhitungan, eksperimen, dan dokumentasi pada bagian yang menjadi tanggung jawab saya telah saya periksa, pahami cara kerjanya, uji secara langsung di komputer lokal, dan siap saya pertanggungjawabkan pada sesi tanya jawab presentasi.
