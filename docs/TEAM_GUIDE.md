# Panduan Kerja Tim (5 Anggota), Alur Handoff & Aturan Git

Dokumen ini memandu kerja paralel 100% online agar tidak terjadi konflik kode, miskomunikasi file, atau kebocoran data.

---

## 1. Pembagian Pemilik Folder & Modul

| Anggota (NIM) | Fokus Utama | Berkas / Folder yang Dikelola |
| --- | --- | --- |
| **Michael Alexander Newton** (`1052224017`) | Lead Arsitektur Pipeline, Integrasi & Dashboard | `config.yaml`, `src/sky_aqi/data/`, `multimedia/stages.py`, `multimedia/pipeline.py`, `features/`, `dashboard/app.py`, `README.md` |
| **Arif Mufti Tharsa** (`105224041`) | Lead Eksperimen 3x3 Kommul, Pemodelan PSD & QC Teknis | `src/sky_aqi/multimedia/experiments.py`, `notebooks/02_modeling_psd.ipynb`, `tests/`, review PR |
| **Razqa** (`105224044`) | Lead Bagian A Kommul & Data Cleaning / EDA PSD | `src/sky_aqi/multimedia/audit.py`, `notebooks/01_eda_cleaning.ipynb`, `outputs/tables/metadata_audit.csv`, grafik `eda_*.png` |
| **Pradana** (`105224006`) | Lead Format Citra, Referensi APA, SDGs & Rekomendasi PSD | `src/sky_aqi/multimedia/format_bench.py`, `outputs/tables/format_comparison.csv`, `docs/`, rekap Logbook Lampiran 1 |
| **Yosafat** (`105224015`) | Lead Bagian D Kommul, Video Demo, Slide & Editor PDF | Proposal M1, Bagian D, Video Demo 3–5 mnt, Slide Progres & UAS, PDF final Kommul (8–12 hlm) & PSD (<= 8 hlm A4) |

---

## 2. Enam Titik Serah-Terima (Handoff H1–H6) & Status Progres (per 1 Jan 2027)

| Handoff | Dari -> Ke | Berkas / Luaran | Target | Status Terkini |
| --- | --- | --- | --- | --- |
| **H1** | Michael -> Razqa & Pradana | `data/raw_all/` (`12.240` citra, `199,18 MB` via Drive) + `data/dataset_manifest.csv` (`train=8.431 / val=1.811 / test=1.998`) | 31 Des | **SELESAI** (manifest & data lokal terverifikasi; tinggal kirim zip/link) |
| **H2** | Michael -> Arif | Pipeline 5 tahap (`run-pipeline`) + `outputs/logs/pipeline_benchmark.json` + folder split bersih | 2 Jan | **BERJALAN** (kode & `8/8` unit test siap; eksekusi 1–2 Jan) |
| **H3 (M2)** | Michael -> Razqa & Arif | `outputs/features/sky_aqi_features.csv` & `sky_aqi_features_q30.csv` (0 NaN + 99 hari-kota Open-Meteo + ISPU) | 3 Jan | **SIAP DIEKSEKUSI** (kode & cache harian siap; eksekusi 2–3 Jan) |
| **H4** | Arif & Razqa -> Pradana & Yosafat | Seluruh CSV hasil & grafik PNG 300 DPI di `outputs/tables/` & `outputs/figures/` | 8–9 Jan | **BELUM** (menunggu H1–H3) |
| **H5** | Arif -> Michael | Model terbaik `outputs/models/model_aqi.joblib` untuk Dashboard | 9 Jan | **BELUM** (menunggu pemodelan PSD) |
| **H6** | Michael & Arif -> Yosafat | Rekaman layar demo pipeline + dashboard & verifikasi `README.md` | 11 Jan | **BELUM** |

**Fokus Kerja 1–2 Jan 2027:** Michael jalankan `run-pipeline` (`M-04`) -> `extract-features` (`M-05`); Arif review kode pipeline (`A-01`); Razqa mulai `audit` & Bagian A (`R-01–R-03`); Pradana mulai `bench-formats` & cek referensi APA (`P-01–P-02`).

---

## 3. Aturan Git, Commit & Penggunaan AI (Anti-Bentrok & Anti-Edit Liar)

1. **DILARANG AI Auto-Commit / Auto-Push:** Proses `git add`, `git commit`, dan `git push` **hanya boleh dilakukan oleh manusia** setelah memeriksa `git diff` dan `git status`. AI hanya menyiapkan kode & usulan pesan commit.
2. **Jangan pernah push langsung file mentah di `data/raw_600/` atau `data/processed/`.** Cek `git status` sebelum `git add`.
3. **Gunakan branch per fitur/orang** agar `main` selalu stabil:
   - `feat/michael-pipeline`
   - `feat/arif-experiments-psd`
   - `feat/razqa-audit-eda`
   - `feat/pradana-format-docs`
   - `feat/yosafat-demo-docs`
4. **Format pesan commit wajib (Conventional Commits):** `<tipe>(<scope>): <ringkasan singkat>`
   - Tipe: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`
   - Contoh: `feat(multimedia): add aligned PSNR/SSIM in 3x3 OFAT experiment`
   - Contoh: `feat(psd): add K-Means vs Hierarchical clustering comparison`
   - Contoh: `docs(report): sync actual audit numbers to Bagian A`
5. **Berkas Terproteksi:** Jangan ubah `config.yaml`, `src/sky_aqi/guardrails.py`, `src/sky_aqi/interfaces.py`, `data/dataset_manifest.csv`, atau `requirements.txt` tanpa diskusi/persetujuan tim terlebih dahulu.
6. **Checklist Pre-Commit Wajib (Sebelum `git commit`):**
   - Jalankan unit test: `PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v`
   - Cek `git status` & `git diff` (bebas path lokal absolut, bebas `.env`, bebas data mentah).
   - Catat perubahan bermakna di [`CHANGELOG.md`](../CHANGELOG.md) (bagian `[Unreleased]`).
   - Catat bantuan AI di berkas pribadi [`docs/ai_logs/`](ai_logs/README.md).

---

## 4. Format Lapor Logbook (Kirim ke Grup WA Tiap Selesai Task)

Setiap selesai satu sub-task, kirim 1 baris ke grup tim agar Pradana mudah merekap Lampiran 1 Kommul:

```text
[Tanggal] | [Nama] | [Bagian A/B/C/D/PSD] | [Durasi Jam] | [Ringkasan Pekerjaan] | [Bukti Commit/Berkas]
```

Contoh:
```text
31 Des 2026 | Razqa | Bagian A | 1,5 jam | Audit metadata Pillow 600 citra & hitung bpp/300 DPI | commit a1b2c3 / outputs/tables/metadata_audit.csv
```

---

## 5. Log Penggunaan AI Pribadi (`docs/ai_logs/`)

Setiap anggota **wajib mengisi berkas AI Log miliknya sendiri** di [`docs/ai_logs/`](ai_logs/README.md) (1 orang = 1 berkas agar tidak bentrok saat merge Git):
- Michael -> [`docs/ai_logs/AI_LOG_michael.md`](ai_logs/AI_LOG_michael.md)
- Arif -> [`docs/ai_logs/AI_LOG_arif.md`](ai_logs/AI_LOG_arif.md)
- Razqa -> [`docs/ai_logs/AI_LOG_razqa.md`](ai_logs/AI_LOG_razqa.md)
- Pradana -> [`docs/ai_logs/AI_LOG_pradana.md`](ai_logs/AI_LOG_pradana.md)
- Yosafat -> [`docs/ai_logs/AI_LOG_yosafat.md`](ai_logs/AI_LOG_yosafat.md)
