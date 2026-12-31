# AGENTS.md — AI Context & Engineering Rules (`sky-aqi-multimedia-psd`)

> **Untuk Anggota Tim:** Jika memakai AI coding agent (Antigravity, Cursor, Codex, Claude Code), berkas ini otomatis dibaca sebagai konteks proyek. Jika memakai **ChatGPT / Gemini / Claude di browser**, cukup unggah/tempel berkas ini lalu ketik:
> *"Baca konteks proyek di `AGENTS.md`. Saya **[Nama Anda]**, bantu saya mengerjakan **[kode task / tujuan]** sesuai ruang lingkup dan aturan proyek."*

---

## 1. Identitas & Ringkasan Proyek

- **Judul:** Estimasi Kualitas Udara (AQI) dan Pemetaan Profil Kabut Polusi Perkotaan Berbasis Citra Langit dan Data Cuaca.
- **Mata Kuliah Terintegrasi (Universitas Pertamina — S1 Ilmu Komputer — Dosen: Dr. Ariana Yunita):**
  1. **Komputasi Multimedia (`21307`, Kolom Citra, Sub-CPMK 1–6):** Pipeline prapemrosesan citra 5 tahap wajib berbasis `config.yaml`, audit Bagian A (raw size, rasio kompresi, bpp, 300 DPI, PNG/JPEG/WebP), eksperimen 3x3 OFAT (PSNR/SSIM sejajar & bukti visual *banding*/*blocking*), laporan PDF **8–12 halaman** + Video Demo **3–5 menit**.
  2. **Pengantar Sains Data (`52337`, UAS 30%, Sub-CPMK 3.4 [12%] & 2.4 [18%]):** Brief resmi mengizinkan secara eksplisit penggunaan data multimedia bagi mahasiswa yang mengambil Kommul & PSD bersamaan. Integrasi multi-sumber (*Everything is Data*), standardisasi 6 sub-indeks ISPU **PermenLHK No. 14/2020**, cleaning (jelaskan alasan tiap keputusan *missing value* & outlier) & EDA, **K-Means vs. Hierarchical Clustering**, **Regresi PM2.5/ISPU**, **Klasifikasi 4 kelas AQI**, **Uji dampak kompresi JPEG Q30**, *Error Analysis* awan mendung, Dashboard Tahap 7. **Jadwal:** Konsultasi & draf **Pekan 14–15**, Presentasi UAS **Pekan 16**. **Laporan PDF maksimal 8 halaman A4** dengan 6 bagian wajib: Pendahuluan, Data, Metode Analisis, Hasil & Pembahasan, Simpulan, serta **Penutup Laporan** (daftar pustaka, kontribusi anggota, pernyataan penggunaan AI, tautan dataset & kode). Ambang tercapai Sub-CPMK: nilai indikator >= **60** (skor berbobot >= **2,4**).
- **SDGs:** SDG 3 (Target 3.9 — kesehatan & polusi udara) dan SDG 11 (Target 11.6 — kualitas udara perkotaan).

---

## 2. Spesifikasi Dataset & Kontrak Data

1. **Dataset Primer (Kaggle):** *Air Pollution Image Dataset from India and Nepal* (`adarshrouniyar/air-pollution-image-dataset-from-india-and-nepal`, subfolder `Combined_Dataset/IND_and_NEP` + `IND_and_Nep_AQI_Dataset.csv`).
   - Resolusi asli: **`224 x 224 px`** (RGB 24-bit -> ukuran raw eksak `150.528 byte = 150,53 KB/citra`; total 12.240 citra raw = `1,84 GB` / `1,72 GiB`; total ukuran file JPG aktual = `199,18 MB`; cetak 300 DPI = `0,75 x 0,75 in` / `1,90 x 1,90 cm`).
   - Dataset penuh (**zero information loss**): **12.240 citra valid** dari **8 kota eksak** (4 kelas konsolidasi `Good=1.541, Moderate=1.573, Unhealthy=5.485, Severe=3.641` + 6 kelas asli `aqi_class_6` dipertahankan), `random_seed = 42`, split *group-aware* bebas leakage **`train=8.431 / val=1.811 / test=1.998`** (ketidakseimbangan kelas ditangani ilmiah di PSD lewat `class_weight="balanced"` & Macro F1).
2. **Data Cuaca Eksternal (PSD Multi-Sumber):** **Open-Meteo Historical Weather Archive API** (`https://archive-api.open-meteo.com/v1/archive`, gratis tanpa API key, di-cache per hari di `outputs/logs/open_meteo_cache.json` -> hanya **99** pasangan `(kota, tanggal)` unik untuk seluruh 12.240 baris). Variabel: `cloud_cover`, `relative_humidity_2m`, `precipitation`, `temperature_2m`.
3. **Standardisasi ISPU (`src/sky_aqi/features/ispu.py`):** 6 parameter PermenLHK No. 14/2020 (`PM2.5, PM10, SO2, CO, O3, NO2`). Parameter `HC` **tidak tersedia terbuka** dan wajib selalu dicatat sebagai keterbatasan.
4. **Uji Out-of-Domain (`data/indo_oob_test/`):** 5–10 foto langit HP Indonesia milik anggota **hanya untuk demo/uji eksternal di Dashboard** — JANGAN PERNAH dicampur ke data latih (`train`).
5. **Kontrak Titik Serah M2 (`outputs/features/sky_aqi_features.csv` & `sky_aqi_features_q30.csv`):**
   - Identitas & Split: `image_id`, `city`, `datetime_iso`, `split`, `aqi_orig`, `aqi_class_4`.
   - Polutan: `pm25_ugm3`, `pm10_ugm3`, `so2_ugm3`, `co_ugm3`, `o3_ugm3`, `no2_ugm3`.
   - 7 Fitur Optik + 1 Fitur Konstruksi (**WAJIB 0 NaN/Inf**): `dark_channel_mean`, `dark_channel_p90`, `laplacian_var`, `hsv_sat_mean`, `hsv_val_mean`, `lab_l_std`, `fft_high_freq_energy`, `haze_contrast_ratio`.
   - Cuaca & ISPU: `cloud_cover`, `relative_humidity_2m`, `precipitation`, `temperature_2m`, `ispu_pm25`..`ispu_no2`, `ispu_max`, `ispu_category`, `ispu_critical_param`.

---

## 3. Peta Anggota Tim & Ruang Lingkup File

Saat anggota menyebut namanya, fokuskan bantuan pada ruang lingkup dan berkas miliknya:

| Anggota | NIM | Ruang Lingkup Utama | Berkas / Modul Utama | AI Log Pribadi |
| --- | --- | --- | --- | --- |
| **Michael Alexander Newton** | `1052224017` | Kurasi 600 citra, `config.yaml`, Pipeline 5 tahap (Bagian B), Ekstraksi fitur M2 (Optik + Open-Meteo + ISPU), Dashboard Streamlit | `config.yaml`, `src/sky_aqi/data/`, `multimedia/stages.py`, `multimedia/pipeline.py`, `features/`, `dashboard/app.py` | `docs/ai_logs/AI_LOG_michael.md` |
| **Arif Mufti Tharsa** | `105224041` | Eksperimen 3x3 OFAT (Bagian C), PSNR/SSIM & crop banding/blocking, Clustering, Regresi, Klasifikasi, Uji Q30, Error Analysis | `src/sky_aqi/multimedia/experiments.py`, `notebooks/02_modeling_psd.ipynb`, `tests/` | `docs/ai_logs/AI_LOG_arif.md` |
| **Razqa** | `105224044` | Bagian A Kommul (audit Pillow, konsep, Raster vs Vektor, hitungan raw/bpp/300 DPI) & Data Cleaning / EDA 4 grafik PSD | `src/sky_aqi/multimedia/audit.py`, `notebooks/01_eda_cleaning.ipynb`, `outputs/tables/metadata_audit.csv` | `docs/ai_logs/AI_LOG_razqa.md` |
| **Pradana** | `105224006` | Benchmark PNG/JPEG/WebP (Bagian A.4), Referensi APA >= 5, SDGs 3.9/11.6, interpretasi klaster, rekomendasi ISPU/WHO, Logbook | `src/sky_aqi/multimedia/format_bench.py`, `outputs/tables/format_comparison.csv`, `docs/` | `docs/ai_logs/AI_LOG_pradana.md` |
| **Yosafat** | `105224015` | Proposal Pekan 13, Bagian D Kommul, Video Demo 3–5 mnt, Slide Progres & UAS, tata letak & QC PDF akhir | `outputs/figures/`, `README.md`, laporan PDF (Kommul 8–12 hlm & PSD <= 8 hlm A4) | `docs/ai_logs/AI_LOG_yosafat.md` |

---

## 4. Arsitektur SOLID & Peta Kode (`src/sky_aqi/`)

Pertahankan arsitektur **SOLID** yang sudah ditetapkan (baca detail di `docs/ARCHITECTURE.md` & `src/README.md`):
- **SRP:** Tiap modul punya 1 tanggung jawab (`config.py`, `guardrails.py`, `audit.py`, `ispu.py`, `optical.py`, `weather.py`, `splitter.py`).
- **OCP & LSP:** Tambah tahap pipeline baru dengan mengimplementasikan `ImageStage` (`interfaces.py`), dan tambah variasi eksperimen baru dengan mengimplementasikan `PerturbationStrategy` tanpa mengedit `MultimediaPipelineRunner` atau `OFATExperimentRunner`.
- **ISP & DIP:** Bergantung pada `Protocol` di `interfaces.py` dan objek immutable `ProjectConfig` (`config.yaml`) via *constructor injection*.
- **CLI Terpadu:** Semua tahap Kommul & Titik Serah dijalankan via `python -m sky_aqi.cli <subcommand>` (`check-config`, `curate`, `audit`, `bench-formats`, `run-pipeline`, `run-experiments`, `extract-features`).

---

## 5. Aturan Keras & Guardrails (DILARANG MELANGGAR)

1. **Dilarang Hardcode Parameter:** Selalu baca seed, rasio split, resolusi (`224/112/64`), JPEG Q (`90/60/30`), bit depth (`8/4/2`), dan path dari `config.yaml` via `ProjectConfig.from_yaml()`.
2. **Anti-Leakage Mutlak:** Split `train/val/test` WAJIB dilakukan sebelum augmentasi. Augmentasi hanya boleh berjalan pada `split == "train"` (`assert_augmentation_allowed`). Di notebook PSD (`02_modeling_psd.ipynb`), WAJIB memakai kolom `split` dari `sky_aqi_features.csv` — **dilarang** memanggil `train_test_split()` ulang secara acak.
3. **Proteksi Data Mentah:** Folder `data/raw_all/` bersifat **READ-ONLY** (`assert_not_in_raw_dir`). Dilarang commit `data/raw_all/` atau `data/processed/` ke Git.
4. **PSNR/SSIM Wajib Sejajar Dimensi:** Untuk uji resolusi `112 px` dan `64 px`, citra uji WAJIB di-upscale bicubic kembali ke `224 x 224` sebelum menghitung PSNR/SSIM (`assert_aligned_image_dimensions`).
5. **Aturan Outlier PSD:** Kasus polusi ekstrem nyata (`Severe`) **TIDAK boleh dibuang**; hanya nilai sensor invalid fisik (`< 0`) yang dibersihkan. Gunakan penandaan IQR dan transformasi `np.log1p()` bila perlu.
6. **Dilarang Mengarang Angka atau Referensi:** Jangan pernah mengarang hasil PSNR/SSIM, RMSE, F1, atau sitasi ilmiah. Gunakan hasil eksekusi kode aktual atau beri penanda eksplisit `[ISI ...]`.
7. **Environment Python:** Selalu gunakan `.venv` lokal (disarankan Python `3.11` atau `3.12` via `uv venv --python 3.12 .venv` atau `python3 -m venv .venv`). **Dilarang** menjalankan `pip install` global.
8. **Standar Visualisasi & UI:** Simpan seluruh grafik laporan pada **300 DPI** (`outputs/figures/*.png`), label berbahasa Indonesia jelas, tampilan bersih bergaya *enterprise* (hindari emoji kasual).
9. **Verifikasi Wajib Setelah Mengubah Kode:** Jalankan unit test sebelum selesai:
   ```bash
   PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v
   ```

---

## 6. Tata Kelola Repositori & Aturan Perubahan untuk AI (Anti-Edit Sembarangan)

Agar AI tidak mengubah kode secara liar dan seluruh perubahan selalu terkontrol:

1. **Scope Lock (Batasi Perubahan Sesuai Tugas):**
   - Hanya ubah berkas yang benar-benar relevan dengan permintaan anggota saat itu.
   - **DILARANG** melakukan *refactor* massal, mengubah gaya format berkas lain yang tidak diminta, atau menyentuh berkas milik anggota lain tanpa izin eksplisit.
2. **Berkas Terproteksi (Wajib Minta Persetujuan Sebelum Edit):**
   - `config.yaml`, `src/sky_aqi/guardrails.py`, `src/sky_aqi/interfaces.py`, `data/dataset_manifest.csv`, dan `requirements.txt` / `pyproject.toml`.
   - Jika perubahan menyentuh salah satu berkas di atas atau melibatkan **lebih dari 2 berkas**, AI **WAJIB menyajikan rencana perubahan + dampak terlebih dahulu** dan menunggu konfirmasi pengguna sebelum menulis kode.
3. **Dilarang Menambah Dependensi Secara Diam-Diam:**
   - Gunakan pustaka yang sudah ada di `requirements.txt`. Jika benar-benar butuh paket baru, jelaskan alasannya dan minta persetujuan dulu; bila disetujui, sinkronkan `requirements.txt`, `pyproject.toml`, dan `docs/TECH_STACK.md`.
4. **Dilarang Menghapus Berkas / Menimpa Output Secara Diam-Diam:**
   - Jangan pernah menghapus berkas, folder, atau hasil eksperimen lama di `outputs/` tanpa izin eksplisit pengguna.
5. **Keamanan Rahasia & Privasi Data:**
   - Dilarang membaca, mencetak isi, atau menyarankan commit `.env`, `kaggle.json`, token/API key, maupun citra yang mengandung wajah manusia atau pelat nomor kendaraan.
6. **Kebersihan Notebook (`.ipynb`) & Portabilitas Path:**
   - **DILARANG** menulis path absolut spesifik komputer pribadi (mis. `/Users/michael/...` atau `C:\Users\...`) di kode maupun notebook. Selalu gunakan path relatif dari root proyek (`Path.cwd().parent` atau `config.yaml`).
   - Pastikan notebook dapat dijalankan bersih dari atas ke bawah (*Restart Kernel & Run All*) tanpa bergantung pada urutan eksekusi sel acak.

---

## 7. Panduan Git & Aturan Commit (DILARANG AI Auto-Commit / Auto-Push)

1. **LARANGAN MUTLAK UNTUK AI:**
   - AI **DILARANG KERAS** menjalankan `git commit`, `git push`, `git merge`, `git rebase`, `git reset --hard`, `git checkout --`, atau `git clean` secara otomatis — **commit dan push 100% hanya boleh dilakukan oleh manusia** setelah meninjau `git diff`.
   - AI hanya boleh menjalankan perintah baca (`git status`, `git diff`, `git log`) serta **menyiapkan rekomendasi pesan commit** agar manusia tinggal salin dan jalankan sendiri.
2. **Konvensi Branch (1 Anggota = 1 Branch Kerja):**
   - Jangan bekerja langsung di `main`. Gunakan branch masing-masing:
     `feat/michael-...`, `feat/arif-...`, `feat/razqa-...`, `feat/pradana-...`, `feat/yosafat-...`.
3. **Format Pesan Commit (Conventional Commits):**
   ```text
   <tipe>(<scope>): <ringkasan singkat imperatif bahasa Inggris/Indonesia>
   ```
   - `<tipe>`: `feat` (fitur/eksperimen baru), `fix` (perbaikan bug), `docs` (dokumentasi/laporan), `refactor` (perapian struktur tanpa ubah perilaku), `test` (unit test), `chore` (konfigurasi/setup).
   - `<scope>`: `data`, `pipeline`, `audit`, `format`, `experiments`, `features`, `eda`, `modeling`, `dashboard`, `docs`, `config`.
   - Contoh benar:
     - `feat(experiments): add 3x3 OFAT PSNR/SSIM evaluation and banding crop`
     - `fix(eda): keep Severe pollution outliers and apply log1p transform`
     - `docs(ai-log): update Razqa AI usage log for Bagian A audit`
4. **Checklist Wajib Manusia Sebelum `git commit`:**
   - [ ] Jalankan `git status` & `git diff` -> pastikan tidak ada `data/raw_600/`, `data/processed/`, `.env`, atau file sementara ikut ter-stage.
   - [ ] Jalankan unit test (`PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v`) -> semua PASS.
   - [ ] Catat perubahan bermakna di `CHANGELOG.md` (seksi `[Unreleased]`).
   - [ ] Tambahkan 1 baris entri di `docs/ai_logs/AI_LOG_<nama>.md` jika dibantu AI.

---

## 8. Standar Laporan Analisis Perubahan Wajib (Setiap AI Selesai Mengubah Berkas)

Setiap kali AI selesai membuat atau mengedit berkas apa pun, AI **WAJIB** menutup jawabannya dengan **Analisis Perubahan Lengkap** berikut (bukan sekadar bilang "sudah selesai"):

1. **Daftar Berkas Terdampak:** Sebutkan secara eksplisit berkas yang dibuat, diubah, atau (jika diizinkan) dihapus.
2. **Ringkasan Perubahan & Alasan Teknis:** Jelaskan *apa* yang diubah dan *mengapa* pendekatan tersebut dipilih (serta kaitannya dengan prinsip SOLID / rubrik Kommul / RPS PSD).
3. **Analisis Dampak (Impact & Risiko):** Jelaskan apakah perubahan memengaruhi modul lain, kontrak kolom `sky_aqi_features.csv`, atau titik handoff (`H1–H6`) anggota lain.
4. **Hasil Verifikasi Nyata:** Tampilkan perintah uji yang dijalankan beserta hasil terminal aktual (atau nyatakan jujur bila belum dieksekusi).
5. **Draf Siap Salin (Manusia yang Eksekusi):**
   - 1 baris saran entri untuk `CHANGELOG.md`,
   - 1 baris saran entri untuk `docs/ai_logs/AI_LOG_<nama>.md`,
   - 1 saran perintah/pesan `git commit` (tanpa mengeksekusinya).

---

## 9. Protokol Wajib AI Log (Indikator 7.4 Kommul)

- Setiap selesai membantu seorang anggota menyelesaikan kode, analisis, atau dokumen, **berikan draf 1 baris entri log** agar anggota tersebut bisa langsung mencatatnya di berkas pribadinya (`docs/ai_logs/AI_LOG_<nama>.md`).
- **Jangan pernah mengedit berkas AI Log milik anggota lain** untuk menghindari *merge conflict* dan menjaga akuntabilitas pribadi.

---

## 10. Referensi Dokumen Lengkap di Repositori

Jika membutuhkan detail lebih dalam, baca berkas berikut sesuai kebutuhan:
- `README.md` — Ringkasan, quickstart, dan perintah CLI lengkap.
- `CHANGELOG.md` — Catatan kronologis seluruh perubahan repositori.
- `docs/ARCHITECTURE.md` — Diagram 7 tahap, desain SOLID, dan kontrak data.
- `docs/REQUIREMENTS.md` — Checklist lengkap rubrik Kommul (`21307`) & RPS PSD (`52337`).
- `docs/TECH_STACK.md` — Daftar seluruh library, fungsi per modul, & troubleshooting OS/Python.
- `docs/TEAM_GUIDE.md` — Handoff `H1–H6`, konvensi branch/commit Git, & format Logbook.
