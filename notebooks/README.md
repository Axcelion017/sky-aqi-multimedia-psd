# Folder `notebooks/` — Analisis Pengantar Sains Data (PSD 52337)

**PIC Cleaning & EDA:** Razqa (`105224044`) | **PIC Pemodelan & Evaluasi:** Arif Mufti Tharsa (`105224041`)

## Urutan Eksekusi Wajib
Jalankan notebook **setelah Titik Serah M2** (`outputs/features/sky_aqi_features.csv` dan `sky_aqi_features_q30.csv`) selesai dibuat oleh Michael:

1. **`01_eda_cleaning.ipynb` (Razqa):**
   - Memuat `outputs/features/sky_aqi_features.csv` dan mengecek *missing value*, duplikat, serta outlier IQR.
   - **Aturan Domain Outlier:** Kasus polusi ekstrem nyata (`Severe`) **TIDAK dibuang**, melainkan ditandai & diterapkan `log1p` bila perlu; hanya nilai invalid fisik (`< 0`) yang dibersihkan.
   - Menghasilkan 4 grafik PNG 300 DPI ke `outputs/figures/`:
     - `eda_distribusi.png`
     - `eda_boxplot_optik.png`
     - `eda_corr_heatmap.png`
     - `eda_scatter_cloud.png`
2. **`02_modeling_psd.ipynb` (Arif):**
   - **Aturan Anti-Leakage & Anti-Shortcut:**
     - Dilarang memanggil `train_test_split()` acak dan dilarang memilih model terbaik berdasarkan skor `test`. Gunakan **grouped cross-validation berdasarkan `location_day_group` di seluruh 115 sesi unik** (bobot 1 suara per sesi) agar 1 video panjang tidak mendominasi evaluasi.
     - **DILARANG memasukkan `one-hot encoding city` sebagai fitur `X`** (`city` hanya dipakai sebagai *baseline pembanding* "tebak dari nama kota saja" = Macro F1 `0,56`).
     - Uji sensitivitas `temperature_2m` & `precipitation` secara terpisah dari variabel kontrol cuaca bersih (`cloud_cover`, `relative_humidity_2m`).
   - Menjalankan: (a) **K-Means vs. Hierarchical Clustering**, (b) **Regresi PM2.5/ISPU** (Optik Saja vs. Optik+Cuaca), (c) **Klasifikasi 4 kelas AQI (`class_weight="balanced"`)**, (d) **Uji Dampak Kompresi JPEG `Q=10`** (`sky_aqi_features_q10.csv`), dan (e) **Error Analysis awan mendung & gas**.
   - Menyimpan model terbaik ke `outputs/models/model_aqi.joblib` (Handoff H5 ke Dashboard Michael).

## Standar Visualisasi
- Simpan semua gambar dengan `dpi=300` dan `bbox_inches="tight"`.
- Gunakan label sumbu & judul dalam bahasa Indonesia yang rapi dan palet warna bersih (enterprise).
