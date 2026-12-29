# Kebutuhan Proyek & Matriks Pemenuhan Rubrik (Kommul 21307 & PSD 52337)

Dokumen ini menjadi daftar periksa tunggal (*requirements checklist*) agar seluruh artefak kode, data, grafik, dan laporan memenuhi 100% kriteria penilaian **Dr. Ariana Yunita** pada kedua mata kuliah.

---

## 1. Kebutuhan Komputasi Multimedia (`21307` — Kolom Citra, Bobot FP 25%)

### Syarat Minimum Dataset & Lingkungan
- [x] Jumlah citra >= 200 & kelas >= 2 -> **Target kita: 600 citra, 4 kelas seimbang (150 x 4)** dari Kaggle *Air Pollution Image Dataset from India and Nepal* (`224 x 224 px`).
- [x] Privasi terjaga -> citra langit & cakrawala bebas wajah manusia/pelat nomor.
- [x] Reproducibility -> `config.yaml`, `requirements.txt`, `README.md`, deterministic `seed=42`.

### Bagian A — Konsep, Metadata, Perhitungan Teknis & Format (PIC: Razqa & Pradana)
- [ ] **A.1 Konsep Citra Digital:** Penjelasan sampling spasial (`224/112/64 px`), kuantisasi (`8/4/2 bit`), ruang warna (`RGB`, `HSV`, `CIE Lab`).
- [ ] **A.2 Raster vs. Vektor:** Perbandingan minimal 5 aspek + justifikasi mengapa foto langit wajib Raster.
- [ ] **A.3 Audit Metadata & Hitungan Teknis:** Hasil aktual Pillow (`audit.py`), ukuran raw (`224 x 224 x 3 = 150.528 byte = 150,53 KB`; 600 citra = `90,32 MB`), rasio kompresi aktual, *bit per pixel* (`bpp`) pasca-kompresi, dan ukuran cetak `300 DPI` (`0,75 x 0,75 in` / `1,90 x 1,90 cm` pada 224 px).
- [ ] **A.4 Perbandingan Format:** Uji **PNG vs. JPEG vs. WebP** pada 4 aspek wajib (ukuran data, kualitas visual, kecepatan akses encode/decode, kompatibilitas) + justifikasi pemilihan.

### Bagian B — Pipeline Prapemrosesan 5 Tahap Wajib (PIC: Michael)
- [ ] **Tahap 1:** Validasi & auto-orientasi EXIF + konversi RGB.
- [ ] **Tahap 2:** Stratified split (`70/15/15`) **SEBELUM augmentasi** (diverifikasi 0 overlap oleh `guardrails.py`).
- [ ] **Tahap 3:** Resize terkendali (`config.yaml`).
- [ ] **Tahap 4:** Transformasi ruang warna + augmentasi ringan **khusus split train**.
- [ ] **Tahap 5:** Normalisasi `[0, 1]` + logging otomatis ukuran MB & waktu proses per tahap (`outputs/logs/pipeline_benchmark.json`).

### Bagian C — Eksperimen 3 x 3 OFAT & Bukti Artefak (PIC: Arif)
- [ ] **Resolusi Spasial:** `224 px` (ref), `112 px`, `64 px`.
- [ ] **Kompresi Lossy JPEG:** `Q=90`, `Q=60`, `Q=30`.
- [ ] **Kuantisasi Warna:** `8-bit` (256 level), `4-bit` (16 level), `2-bit` (4 level).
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

Mengacu pada RPS resmi PSD `52337` (Dr. Ariana Yunita):

| Indikator Rubrik RPS | Bobot | Target Pemenuhan di Repositori | PIC |
| --- | --- | --- | --- |
| **1. Perumusan Masalah (Sub-CPMK 3.4)** | 10% | Problem statement kesenjangan stasiun SPKU, keterkaitan **SDG 3.9 & SDG 11.6**, pertanyaan analitis RQ1–RQ3. | Pradana, Semua |
| **2. Pengumpulan Multi-Sumber & Pra-pemrosesan (Sub-CPMK 3.4)** | 30% | Integrasi 3 sumber (*Everything is Data*): Fitur optik citra (`Kommul`) + Sensor polutan Kaggle + Open-Meteo Historical Weather API; standardisasi **6 sub-indeks ISPU PermenLHK No. 14/2020** (mencatat `HC` tidak tersedia terbuka); cleaning, cek outlier IQR, konstruksi `haze_contrast_ratio`, `log1p`, scaling. | Michael (builder), Razqa (cleaning) |
| **3. Implementasi Teknik Analisis & Evaluasi (Sub-CPMK 2.4)** | 30% | EDA visual (4 grafik 300 DPI + korelasi Spearman/Pearson), **K-Means vs. Hierarchical Clustering** (Silhouette & profil klaster), **Regresi PM2.5/ISPU** (RMSE, MAE, R2), **Klasifikasi 4 kelas AQI** (Macro F1, Confusion Matrix), **Uji Dampak Kompresi JPEG Q30** (`delta-F1`, `delta-RMSE`), dan **Error Analysis awan/gas**. | Razqa (EDA), Arif (Modeling) |
| **4. Simpulan, Rekomendasi & Keterbatasan (Sub-CPMK 2.4)** | 30% | Simpulan menjawab RQ1–RQ3, rekomendasi dapat ditindaklanjuti berbasis ISPU/WHO untuk masyarakat/DLH/sistem CCTV, serta pembahasan jujur keterbatasan (domain shift India–Indonesia, awan mendung, gas tak kasatmata). | Pradana, Yosafat |

### Batas Wajib Luaran PSD
- **Laporan Final Project PSD:** **MAKSIMAL 8 HALAMAN A4**, dikumpulkan **Pekan 15** di e-learning (terpisah dari Laporan Kommul).
- **Presentasi UAS:** Pekan 16 (menggunakan 1 Slide Presentasi Terpadu bersama Kommul).
- **Konfirmasi Administratif:** RPS PSD mencantumkan 3–4 mahasiswa sedangkan Kommul 3–5 mahasiswa -> **wajib konfirmasi persetujuan formasi 5 mahasiswa** kepada Dr. Ariana Yunita di awal Pekan 13.
