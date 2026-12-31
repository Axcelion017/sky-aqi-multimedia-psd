# Arsitektur Sistem & Desain SOLID — `sky-aqi-multimedia-psd`

Dokumen ini menjelaskan arsitektur integrasi 7 tahap antara **Komputasi Multimedia (`21307`)** dan **Pengantar Sains Data (`52337`)**, penerapan prinsip **SOLID** di kode Python, kontrak data antar-modul, serta mekanisme **Guardrails** untuk mencegah kesalahan metodologi.

---

## 1. Peta Integrasi 7 Tahap (Kommul <-> PSD)

```mermaid
flowchart LR
    T1["Tahap 1: Perumusan Masalah\n(SDG 3.9 & 11.6)"]
    T2["Tahap 2: Akuisisi & Kurasi\n600 Citra Kaggle (224x224)\n+ Audit Bagian A"]
    T3["Tahap 3: Pipeline 5 Tahap\n(config.yaml + Anti-Leak)\n& Eksperimen 3x3 OFAT"]
    T4["Tahap 4: TITIK SERAH\nsky_aqi_features.csv\n(7 Fitur Optik + Cuaca + ISPU)"]
    T5["Tahap 5: Cleaning & EDA\n(Outlier IQR, Korelasi,\n4 Grafik 300 DPI)"]
    T6["Tahap 6: Pemodelan PSD\n(K-Means vs Hierarchical,\nRegresi, Klasifikasi, Uji Q30)"]
    T7["Tahap 7: Penyajian\n(Dashboard Streamlit,\nVideo Demo & 2 Laporan)"]

    T1 --> T2 --> T3 --> T4 --> T5 --> T6 --> T7
```

**Batas Penilaian Tegas:**
- **Komputasi Multimedia (`src/sky_aqi/multimedia/`):** Tahap 2, Tahap 3, dan sisi ekstraksi Tahap 4 (kualitas sinyal piksel, efisiensi penyimpanan MB/bpp, PSNR/SSIM, artefak banding/blocking).
- **Pengantar Sains Data (`notebooks/` & `src/sky_aqi/features/`):** Sisi integrasi multi-sumber Tahap 4 (*Everything is Data* — Yunita et al., 2022), Tahap 5, Tahap 6, dan rekomendasi berbasis data di Tahap 7.

---

## 2. Penerapan Prinsip SOLID di `src/sky_aqi/`

| Prinsip | Implementasi Nyata di Repositori | Manfaat bagi Tim 5 Orang |
| --- | --- | --- |
| **S — Single Responsibility Principle** | Tiap berkas memiliki tepat 1 tanggung jawab: `config.py` (konfigurasi), `guardrails.py` (validasi pengaman), `audit.py` (Bagian A), `ispu.py` (rumus PermenLHK No. 14/2020), `optical.py` (7 fitur optik), `weather.py` (Open-Meteo API). | Razqa, Pradana, Arif, dan Michael bisa bekerja paralel tanpa konflik merge pada satu berkas raksasa. |
| **O — Open/Closed Principle** | Menambah tahap pipeline baru, fitur optik baru, atau variasi eksperimen baru (mis. WebP Q atau Gaussian blur) cukup membuat kelas baru yang memenuhi `ImageStage` / `PerturbationStrategy` tanpa mengubah orkestrator `PipelineRunner` atau `OFATExperimentRunner`. | Eksperimen tambahan pasca-umpan balik dosen pada 6 Jan mudah ditambahkan tanpa merusak kode yang sudah lolos uji. |
| **L — Liskov Substitution Principle** | Semua kelas tahap (`ExifOrientStage`, `ResizeStage`, `ColorAugmentStage`, `NormalizeStage`) menerima dan mengembalikan `ImageRecord` dengan kontrak seragam; semua `PerturbationStrategy` mengembalikan array `uint8 (H, W, 3)` siap banding dimensi. | Setiap tahap atau strategi bisa ditukar/diuji secara terpisah tanpa menimbulkan *runtime bug*. |
| **I — Interface Segregation Principle** | `interfaces.py` memecah abstraksi menjadi *Protocol* kecil dan fokus (`ImageStage`, `PerturbationStrategy`, `OpticalFeatureExtractor`, `WeatherProvider`, `QualityMetric`). | Kelas `ISPUCalculator` atau `PillowMetadataAuditor` tidak dipaksa mengimplementasikan metode yang tidak mereka butuhkan. |
| **D — Dependency Inversion Principle** | `PipelineRunner`, `OFATExperimentRunner`, dan `FeatureTableBuilder` menerima abstraksi (`Protocol`) & objek `ProjectConfig` via *constructor injection*, bukan bergantung langsung pada API eksternal atau path hardcode. | Unit test dapat menyuntikkan `NullWeatherProvider` / mock tanpa akses internet; konfigurasi seluruhnya dikendalikan `config.yaml`. |

---

## 3. Arsitektur Pipeline Citra 5 Tahap Wajib (Bagian B Kommul)

```text
[Citra Raw 224x224] (READ-ONLY)
   │
   ├─► Tahap 1: ExifOrientStage      -> Validasi baca Pillow, auto-orient EXIF, paksa RGB 3-kanal
   ├─► Tahap 2: Anti-Leakage Split   -> Split 70/15/15 (420/90/90) SEBELUM augmentasi (seed=42)
   ├─► Tahap 3: ResizeStage          -> Resize bicubic ke baseline_size (224x224) dari config.yaml
   ├─► Tahap 4: ColorAugmentStage    -> Konversi/cek ruang warna + augmentasi ringan KHUSUS split=="train"
   └─► Tahap 5: NormalizeStage       -> Normalisasi float32 [0,1] + simpan PNG bersih + log MB & detik
```

> **Pencegahan Kebocoran Data (Anti-Leakage):** `ColorAugmentStage` memanggil `guardrails.assert_augmentation_allowed(record.split)` pada setiap citra. Jika augmentasi tidak sengaja diaktifkan untuk `val` atau `test`, program **langsung berhenti dengan `AntiLeakageError`**.

---

## 4. Kontrak Data Titik Serah (`outputs/features/sky_aqi_features.csv`) & Pemetaan Variabel ke RQ1–RQ3

Tabel ini merupakan kontrak resmi serah-terima antara **Kommul (Michael)** dan **PSD (Razqa & Arif)** pada Milestone M2 (3 Januari 2027), dilengkapi audit relevansi 3 tingkat agar tidak ada kebocoran target maupun *shortcut* lokasi:

> **Catatan Struktur Data & Satuan:** `12.240` citra berasal dari **`115` sesi pengambilan unik** `(city, datetime_iso)` pada 8 kota (banyak citra merupakan potongan frame video). Lisensi dataset di repositori sumber adalah **CC BY-NC-SA 3.0 IGO** (Utomo dkk., 2023; Rouniyar, 2023). Data polutan India di CSV mentah berupa skor sub-indeks CPCB (terbukti `35/115` sesi memiliki `PM2.5 > PM10`), dan satuan `CO` berbeda antar negara/kota.

### A. Variabel Inti (`X_optik` + `Z_cuaca_bersih`) — Sangat Relevan untuk Model
| Kelompok | Nama Variabel | Tipe & Satuan | Sumber | Keterkaitan ke Tujuan & RQ1–RQ3 |
| --- | --- | --- | --- | --- |
| Prediktor Optik | `dark_channel_mean`, `dark_channel_p90` | `float` `[0–1]` | `optical.py` (He et al., 2011) | Ketebalan kabut optik (*Mie scattering*) -> **RQ1 & RQ2** *(cek multikolinearitas di EDA)*. |
| Prediktor Optik | `hsv_sat_mean` | `float` `[0–1]` | `optical.py` (HSV) | Pudarnya saturasi biru langit menuju kelabu -> **RQ1 & RQ2**. |
| Prediktor Optik | `laplacian_var`, `fft_high_freq_energy` | `float` | `optical.py` (OpenCV/FFT) | Ketajaman tepi & energi frekuensi tinggi yang melemah akibat kabut/kompresi -> **RQ1, RQ2 & RQ3**. |
| Prediktor Optik | `lab_l_std` | `float` | `optical.py` (CIE Lab) | Kontras pencahayaan global langit-cakrawala -> **RQ1 & RQ2**. |
| Kontrol Cuaca | `cloud_cover`, `relative_humidity_2m` | `float` (`%`) | Open-Meteo Archive API | **Kunci kontrol cuaca:** memisahkan mendung/lembap alami dari kabut PM2.5 -> **RQ1, RQ2 & Error Analysis**. |

### B. Variabel Relevan Bersyarat (Wajib Diuji Sensitivitasnya di EDA)
| Nama Variabel | Sumber | Catatan Audit Kritis |
| --- | --- | --- |
| `hsv_val_mean` | `optical.py` | Rentan *noise* *auto-exposure* kamera & jam foto; cek signifikansinya di EDA. |
| `haze_contrast_ratio` | Rekayasa fitur | Pertahankan bila terbukti menambah daya pisah di atas `dark_channel_mean` & `lab_l_std`. |
| `temperature_2m` | Open-Meteo | **Hati-hati proxy lokasi/musim** (Delhi dingin = Severe); uji terpisah agar model tidak menghafal kota. |
| `precipitation` | Open-Meteo | Varians sering mendekati 0 di foto siang; lebih tepat sebagai *flag* filter hujan. |

### C. Variabel Identitas, Target (`Y`), dan Variabel yang DILARANG Masuk Fitur `X`
| Kelompok | Nama Variabel | Aturan Penggunaan Tegas |
| --- | --- | --- |
| Identitas & Grup Anti-Leakage | `image_id`, `city`, `datetime_iso`, `location_day_group`, `split` | **DILARANG `one-hot encoding city` sebagai fitur `X`!** Menebak dari `city` saja sudah menghasilkan Macro F1 `0,56`. `city` & `location_day_group` hanya untuk join Open-Meteo, *grouped CV* 115 sesi, dan *baseline* pembanding. |
| Target Polusi & ISPU (`Y`) | `pm25_ugm3` (dan `pm25_conc_ugm3` pasca-konversi CPCB), `pm10_ugm3`/`pm10_conc_ugm3`, `ispu_max`, `ispu_category`, `aqi_class_4`, `aqi_class_6` | Target utama Regresi, Klasifikasi, & rekomendasi kesehatan **PermenLHK No. 14/2020** (SDG 3.9/11.6). Dilarang masuk `X`. |
| Metadata Gas (Error Analysis) | `so2_ugm3`, `co_ugm3`, `o3_ugm3`, `no2_ugm3`, `aqi_orig` | Khusus untuk **Error Analysis** polutan gas tak kasatmata; tidak dipaksakan ke ISPU lintas kota karena satuan `CO` tercampur (dan `HC` tidak tersedia terbuka). |

Selain `sky_aqi_features.csv` (baseline `224x224` PNG), `extract-features` menghasilkan `sky_aqi_features_q10.csv` (citra dikompresi JPEG `Q=10`, level terberat yang juga diuji di Bagian C Kommul) untuk menguji penurunan performa model PSD akibat kompresi agresif.

---

## 5. Daftar Guardrails Aktif (`src/sky_aqi/guardrails.py`)

1. **`AntiLeakageError`**: Mencegah irisan `image_id` antar `train/val/test`, mencegah grup lokasi-jam yang sama tersebar ke dua split, dan memblokir augmentasi pada `val`/`test`.
2. **`ReadOnlyDataError`**: Mencegah fungsi tulis/hapus apa pun menyentuh folder `data/raw_600/`.
3. **`DimensionMismatchError`**: Memastikan citra uji (mis. `112px` atau `64px`) sudah di-upscale sejajar ke `(224, 224, 3)` sebelum menghitung PSNR/SSIM terhadap referensi.
4. **`DatasetContractError`**: Menolak penyimpanan `sky_aqi_features.csv` bila jumlah baris tidak cocok dengan manifest, kolom wajib hilang, atau fitur optik mengandung `NaN`/`Inf`.
5. **`ConfigValidationError`**: Menolak `config.yaml` yang tidak valid sebelum pipeline sempat berjalan.

---

## 6. Referensi Tech Stack & Dependencies

Rincian lengkap pustaka Python (`Pillow`, `opencv-python-headless`, `scikit-image`, `scikit-learn`, `streamlit`, dll.), sumber API eksternal (Open-Meteo), serta panduan kompatibilitas Python `3.10–3.13` terdokumentasi di [`TECH_STACK.md`](TECH_STACK.md).
