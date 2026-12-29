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
| 3 | [Tanggal] | [Nama AI] | [Mis. Bagian B / Pipeline 5 Tahap] | [Ringkasan bantuan yg diminta] | [Bagian kode/ide yang dipakai] | [Apa yang diperiksa, diuji, & dimodifikasi sendiri] | [Link commit / file] |

---

## Pernyataan Tanggung Jawab Pribadi

Saya menyatakan bahwa seluruh kode, perhitungan, eksperimen, dan dokumentasi pada bagian yang menjadi tanggung jawab saya telah saya periksa, pahami cara kerjanya, uji secara langsung di komputer lokal, dan siap saya pertanggungjawabkan pada sesi tanya jawab presentasi.
