# Kebutuhan Proyek & Matriks Pemenuhan Rubrik (Kommul 21307 & PSD 52337)

Dokumen ini menjadi daftar periksa tunggal (*requirements checklist*) agar seluruh artefak kode, data, grafik, dan laporan memenuhi 100% kriteria penilaian **Dr. Ariana Yunita** pada kedua mata kuliah.

---

## 1. Kebutuhan Komputasi Multimedia (`21307` — Kolom Citra, Bobot FP 25%)

### Syarat Minimum Dataset & Lingkungan
- [x] Jumlah citra >= 200 & kelas >= 2 -> **Dataset kita: PENUH 12.240 citra (`199,18 MB`, `115` sesi unik, 0 data terbuang; lisensi CC BY-NC-SA 3.0 IGO, Utomo dkk. 2023 & Rouniyar 2023)** dari Kaggle *Air Pollution Image Dataset from India and Nepal* (`224 x 224 px`, 8 kota, 6 kelas asli + 4 kelas konsolidasi, split bebas kebocoran hari `train=7.943 [76 sesi] / val=2.466 [21 sesi] / test=1.831 [18 sesi]`).
- [x] Privasi terjaga -> citra langit & cakrawala bebas wajah manusia/pelat nomor.
- [x] Reproducibility -> `config.yaml`, `requirements.txt`, `README.md`, deterministic `seed=42`.

### Bagian A — Konsep, Metadata, Perhitungan Teknis & Format (PIC: Razqa & Pradana)
- [ ] **A.1 Konsep Citra Digital:** Penjelasan sampling spasial (`224/112/64 px`), kuantisasi (`8/4/2 bit`), ruang warna (`RGB`, `HSV`, `CIE Lab`).
- [ ] **A.2 Raster vs. Vektor:** Perbandingan minimal 5 aspek + justifikasi mengapa foto langit wajib Raster.
- [ ] **A.3 Audit Metadata & Hitungan Teknis:** Hasil aktual Pillow (`audit.py`), ukuran raw (`224 x 224 x 3 = 150.528 byte = 150,53 KB`; 12.240 citra = `1.842.462.720 byte = 1,84 GB` / `1,72 GiB`; ukuran JPG aktual = `199,18 MB`, rata-rata `16,27 KB`, rasio `9,25 : 1`, `2,59 bpp`), dan ukuran cetak `300 DPI` (`0,75 x 0,75 in` / `1,90 x 1,90 cm` pada 224 px).
- [ ] **A.4 Perbandingan Format:** Uji **PNG vs. JPEG vs. WebP** pada 4 aspek wajib (ukuran data, kualitas visual, kecepatan akses encode/decode, kompatibilitas) + justifikasi pemilihan.

### Bagian B — Pipeline Prapemrosesan 5 Tahap Wajib (PIC: Michael)
- [x] **Tahap 1 (Kode Siap):** Validasi & auto-orientasi EXIF + konversi RGB (`ExifOrientRGBStage`).
- [x] **Tahap 2 (Selesai & Terverifikasi):** Stratified split berbasis `location_day_group` & sesi (`train=7.943 [76 sesi] / val=2.466 [21 sesi] / test=1.831 [18 sesi]`, **0 hari bocor lintas split**) **SEBELUM augmentasi** (`data/dataset_manifest.csv`, `10/10` unit test PASS).
- [x] **Tahap 3 (Kode Siap):** Resize terkendali (`224x224` bicubic dari `config.yaml` — `ResizeStage`).
- [x] **Tahap 4 (Kode Siap):** Konversi ruang warna eksplisit **HSV & CIE Lab** + augmentasi *horizontal flip* **khusus split train** (`brightness_jitter_delta=0.0` agar sinyal kabut tidak rusak — `ColorAndTrainAugmentStage`).
- [ ] **Tahap 5 (Eksekusi `run-pipeline`):** Normalisasi float32 `[0, 1]` (+ simpan sampel `.npy` & helper loader) + logging otomatis ukuran MB per tahap, `random_seed`, dan versi library (`outputs/logs/pipeline_benchmark.json`).

### Bagian C — Eksperimen 3 x 3 OFAT & Bukti Artefak (PIC: Arif)
- [ ] **Resolusi Spasial:** `224 px` (ref PNG), `112 px`, `64 px`.
- [ ] **Kompresi Lossy JPEG:** `Q=95`, `Q=50`, `Q=10` (selaras Proposal Pekan 13).
- [ ] **Kuantisasi Warna:** `8-bit` (256 level), `6-bit` (64 level), `4-bit` (16 level — selaras Proposal Pekan 13).
- [ ] **Metrik Sejajar:** PSNR (dB) & SSIM dihitung setelah penyelarasan dimensi ke `224 x 224` (dijaga `assert_aligned_image_dimensions`).
- [ ] **Bukti Visual Artefak:** Panel perbandingan side-by-side + crop zoom area langit yang membuktikan *banding* (4-bit/2-bit) dan *blocking* 8x8 DCT (JPEG `Q=30`).

### Bagian D, Laporan & Presentasi (PIC: Yosafat & Semua)
- [ ] Rekomendasi konfigurasi optimal (arsip/training vs. distribusi/dashboard) berbasis angka Bagian C.
- [ ] Keterbatasan & risiko (awan mendung, polutan gas, resolusi rendah).
- [ ] Minimal 3 referensi ilmiah APA 7th (target kita >= 5 referensi primer).
- [ ] Pernyataan kontribusi anggota & pernyataan penggunaan AI.
- [ ] **Lampiran 1:** Logbook kelompok lengkap (Pekan 13–16).
- [ ] **Lampiran 2:** Peer assessment individu di Moodle.
- [ ] **Luaran:** Proposal PDF (2–3 hlm, Pekan 13), Laporan PDF Final (**8–12 halaman**), Repo GitHub dapat dijalankan ulang, **Video Demo 3–5 menit**, Presentasi Final.

---

## 2. Kebutuhan Pengantar Sains Data (`52337` — UAS Final Project, Bobot 30%)

Mengacu pada **Brief Resmi Final Project Pengantar Sains Data (`52337`, 3 SKS, Semester 3 Ganjil — Dr. Ariana Yunita)**:

- **Catatan Khusus Resmi:** *"Untuk mahasiswa yang mengambil mata kuliah Komputasi Multimedia dan Pengantar Sains Data secara bersamaan, data yang diambil dapat berupa data multimedia (video, audio, image)."*
- **Capaian Pembelajaran & Bobot Akhir (30% Nilai Akhir / Pengganti UAS):**
  - **Sub-CPMK 3.4 (C3, CPL-H) — 12% nilai akhir:** Merumuskan masalah, mengumpulkan data, dan menyusunnya menjadi dataset yang sesuai kasus (Indikator 1 = 10%, Indikator 2 = 30%).
  - **Sub-CPMK 2.4 (C4, CPL-C) — 18% nilai akhir:** Memilih dan menerapkan teknik analisis yang sesuai, lalu menyimpulkan hasilnya secara tajam (Indikator 3 = 30%, Indikator 4 = 30%).
- **Rumus Penilaian & Ambang Lulus Sub-CPMK:**
  - `Nilai = Σ (bobot indikator × skor ÷ 4) × 100` (Skala skor: Sangat Baik = 4, Baik = 3, Cukup = 2, Kurang = 1).
  - Sub-CPMK dinyatakan tercapai bila nilai indikator terkait minimal **60** (rata-rata skor berbobot minimal **2,4**).

| Indikator Rubrik Resmi PSD | Bobot | Syarat Skor 4 (Sangat Baik) | Target Pemenuhan di Proyek Ini | PIC |
| --- | --- | --- | --- | --- |
| **1. Perumusan masalah (Sub-CPMK 3.4)** | 10% | Masalah nyata dirumuskan jelas & didukung informasi/referensi relevan; tujuan analisis dan manfaat bagi pemangku kepentingan eksplisit. | Kesenjangan stasiun SPKU/BMKG (PermenLHK 14/2020 & WHO 2021), SDG 3.9 & 11.6, RQ1–RQ3, serta manfaat eksplisit untuk warga, pengembang kamera hemat, & instansi lingkungan. | Pradana, Semua |
| **2. Pengumpulan data & pembentukan dataset (Sub-CPMK 3.4)** | 30% | Data dikumpulkan dari sumber relevan & terdokumentasi, diintegrasikan dan dibersihkan dengan teknik tepat hingga siap dianalisis. | Integrasi 3 sumber (*Everything is Data*): **seluruh 12.240 citra Kaggle** (`Combined_Dataset/IND_and_NEP`, 8 kota, split `8.431/1.811/1.998`, 0 data terbuang) + 7 fitur optik Kommul + Open-Meteo API (99 hari-kota unik) + 6 sub-indeks ISPU; jelaskan alasan tiap keputusan pra-pemrosesan (*missing value*, outlier IQR, `log1p`, `class_weight="balanced"`, scaling). | Michael (builder), Razqa (cleaning) |
| **3. Implementasi teknik analisis (Sub-CPMK 2.4)** | 30% | Teknik analisis (EDA, asosiasi, clustering, atau pemodelan sederhana) dipilih sesuai masalah, diterapkan benar, dan hasilnya dievaluasi. | EDA visual & korelasi Spearman, **K-Means vs. Hierarchical Clustering** (Silhouette & Davies-Bouldin), **Regresi PM2.5/ISPU** (RMSE, MAE, R2), **Klasifikasi 4 kelas AQI** (Macro F1, Confusion Matrix), **Uji dampak kompresi JPEG Q30**, & *Error Analysis* awan/gas. | Razqa (EDA), Arif (Modeling) |
| **4. Simpulan & ketajaman analisis (Sub-CPMK 2.4)** | 30% | Simpulan menjawab rumusan masalah, didukung bukti dari data, disertai rekomendasi yang dapat ditindaklanjuti & keterbatasan analisis; dipresentasikan jelas. | Jawaban terukur atas RQ1–RQ3, rekomendasi konkret berbasis ISPU/WHO untuk 3 pemangku kepentingan, keterbatasan objektif (domain shift India–Indonesia, awan mendung, polutan gas, ketiadaan HC). | Pradana, Yosafat |

### Susunan Resmi 6 Bagian Laporan PSD (WAJIB Maksimal 8 Halaman A4)
1. [ ] **Pendahuluan:** latar belakang, rumusan masalah, tujuan, dan pemangku kepentingan.
2. [ ] **Data:** sumber, cara pengumpulan, integrasi, pra-pemrosesan (beserta alasan tiap keputusan *missing value* & outlier), dan deskripsi dataset akhir.
3. [ ] **Metode analisis:** teknik yang dipilih dan alasannya.
4. [ ] **Hasil dan pembahasan:** temuan, visualisasi, evaluasi (mis. Silhouette, RMSE/R2, Macro F1), dan interpretasi.
5. [ ] **Simpulan:** jawaban atas masalah, rekomendasi yang dapat ditindaklanjuti, dan keterbatasan analisis.
6. [ ] **Penutup laporan (WAJIB):** daftar pustaka, **kontribusi anggota**, **pernyataan penggunaan AI**, serta **tautan dataset dan kode** (GitHub `sky-aqi-multimedia-psd`, Kaggle, Open-Meteo).

### Ketentuan Wajib & Jadwal Resmi PSD
- **Jadwal:** **Pekan 14–15** = Konsultasi, umpan balik draf, dan pengumpulan laporan (menyiapkan rumusan masalah, dataset, teknik analisis, dan draf laporan); **Pekan 16 (UAS)** = Presentasi (bahan presentasi & laporan).
- **Ketentuan Etika & Penguasaan:** Studi kasus & data mentah tiap kelompok harus berbeda; data pribadi dianonimkan & mengikuti izin platform; **setiap anggota harus mampu menjelaskan seluruh isi proyek**.
- **Konfirmasi Formasi Kelompok:** Brief PSD mencantumkan **3–4 mahasiswa** (Kommul 3–5 mahasiswa) -> konfirmasi persetujuan formasi 5 mahasiswa kepada Dr. Ariana Yunita.
