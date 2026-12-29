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

## 4. Kontrak Data Titik Serah (`outputs/features/sky_aqi_features.csv`)

Tabel ini merupakan kontrak resmi serah-terima antara **Kommul (Michael)** dan **PSD (Razqa & Arif)** pada Milestone M2 (3 Januari 2027).

| Kelompok Kolom | Nama Kolom | Tipe | Sumber | Keterangan |
| --- | --- | --- | --- | --- |
| Identitas & Split | `image_id`, `city`, `datetime_iso`, `split` | `str` | Manifest | `split` ∈ `{train, val, test}`, 0 overlap antar split |
| Label Polutan | `pm25_ugm3`, `pm10_ugm3`, `so2_ugm3`, `co_ugm3`, `o3_ugm3`, `no2_ugm3`, `aqi_orig`, `aqi_class_4` | `float` / `str` | Kaggle CSV | 4 kelas: `Good`, `Moderate`, `Unhealthy`, `Severe` |
| 7 Fitur Optik | `dark_channel_mean`, `dark_channel_p90`, `laplacian_var`, `hsv_sat_mean`, `hsv_val_mean`, `lab_l_std`, `fft_high_freq_energy` | `float` | `optical.py` | **WAJIB 0 NaN** (divalidasi `validate_feature_table_contract`) |
| Fitur Konstruksi | `haze_contrast_ratio` | `float` | `optical.py` | `dark_channel_mean / (lab_l_std + 1e-6)` |
| Cuaca Eksternal | `cloud_cover`, `relative_humidity_2m`, `precipitation`, `temperature_2m` | `float` | Open-Meteo | Diambil berdasarkan koordinat kota + tanggal historis (cached) |
| Standardisasi ISPU | `ispu_pm25`, `ispu_pm10`, `ispu_so2`, `ispu_co`, `ispu_o3`, `ispu_no2`, `ispu_max`, `ispu_category`, `ispu_critical_param` | `float` / `str` | `ispu.py` | Sesuai **PermenLHK No. 14/2020** (catatan: `HC` tidak tersedia terbuka) |

Selain `sky_aqi_features.csv` (baseline `224x224` PNG), `extract-features` juga menghasilkan `sky_aqi_features_q30.csv` (citra dikompresi JPEG `Q=30` terlebih dahulu) untuk menguji penurunan performa model PSD akibat kompresi agresif.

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
