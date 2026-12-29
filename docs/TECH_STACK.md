# Tech Stack & Dependencies — `sky-aqi-multimedia-psd`

Dokumen ini menjelaskan seluruh teknologi, pustaka Python (*dependencies*), sumber data/API eksternal, serta catatan kompatibilitas lingkungan agar seluruh 5 anggota tim (macOS maupun Windows) dapat menjalankan repositori tanpa konflik versi.

---

## 1. Ringkasan Tech Stack

| Lapisan | Teknologi / Alat | Peran dalam Proyek |
| --- | --- | --- |
| **Bahasa & Runtime** | **Python 3.10 – 3.13** *(disarankan 3.11 / 3.12)* | Bahasa utama untuk pipeline citra, ekstraksi fitur, pemodelan PSD, & dashboard. |
| **Manajemen Environment** | **`venv` + `pip`** (standar) atau **`uv`** | Isolasi dependensi lokal di `.venv/` agar tidak merusak Python global. |
| **Konfigurasi & Reproducibility** | **YAML (`config.yaml`)**, `pyproject.toml`, `requirements.txt` | Sentralisasi seluruh hyperparameter (`seed=42`, split `70/15/15`, `224/112/64 px`, JPEG Q, bit depth). |
| **Pengolahan Citra (Kommul)** | **Pillow**, **OpenCV (`opencv-python-headless`)**, **scikit-image**, **SciPy** | Audit metadata EXIF/DPI, resize/konversi warna RGB-HSV-Lab, Dark Channel Prior, Laplacian, FFT, PSNR/SSIM, & konversi PNG/JPEG/WebP. |
| **Data Science & ML (PSD)** | **NumPy**, **pandas**, **scikit-learn**, **joblib** | Data cleaning, outlier IQR, standardisasi ISPU, K-Means vs. Hierarchical Clustering, Regresi PM2.5, Klasifikasi AQI, & persistensi model. |
| **Visualisasi & Eksplorasi** | **Matplotlib**, **Seaborn**, **JupyterLab / VS Code Notebooks** | Grafik 300 DPI untuk Laporan Kommul & PSD, panel zoom artefak banding/blocking, & analisis interaktif. |
| **Dashboard Prototipe (Tahap 7)** | **Streamlit** | Antarmuka web ringan untuk unggah foto langit, menampilkan peta Dark Channel, prediksi AQI/ISPU & saran kesehatan. |
| **Sumber Data & Open API** | **Kaggle Dataset** + **Open-Meteo Archive API** (`requests`) | 600 citra langit & sensor polutan Kaggle + data cuaca historis gratis tanpa API key (`cloud_cover`, `humidity`, `precipitation`, `temperature`). |
| **Kualitas Kode & Testing** | **`unittest` / `pytest`**, **Ruff** | Verifikasi otomatis guardrails (anti-leakage, read-only raw, dimensi PSNR/SSIM, kontrak CSV) & konsistensi gaya kode. |
| **Kolaborasi & Versi** | **Git & GitHub** | Branching per anggota, Pull Request review (Michael & Arif), & jejak bukti commit untuk Logbook Lampiran 1. |

---

## 2. Daftar Lengkap Dependencies Python (`requirements.txt`)

### A. Core Data, Konfigurasi & API
| Paket | Versi Min. | Fungsi Spesifik di Proyek | Dipakai di Modul | Jalur |
| --- | --- | --- | --- | --- |
| `numpy` | `>=1.26.0` | Representasi array piksel `(H, W, 3)`, kuantisasi bit, operasi matriks, & 2D FFT. | `stages.py`, `experiments.py`, `optical.py`, `notebooks/` | Kommul & PSD |
| `pandas` | `>=2.2.0` | Manipulasi `dataset_manifest.csv`, `sky_aqi_features.csv`, cleaning, & tabel metrik. | `notebooks/`, `dashboard/app.py` | PSD & Dashboard |
| `PyYAML` | `>=6.0.1` | Memuat & memvalidasi `config.yaml` ke objek `ProjectConfig`. | `config.py` | Kommul & PSD |
| `requests` | `>=2.31.0` | Mengambil data cuaca historis dari Open-Meteo Archive API dengan caching lokal. | `features/weather.py` | PSD |

### B. Pengolahan Citra & Multimedia (Komputasi Multimedia `21307`)
| Paket | Versi Min. | Fungsi Spesifik di Proyek | Dipakai di Modul | Jalur |
| --- | --- | --- | --- | --- |
| `Pillow` (`PIL`) | `>=10.3.0` | Audit metadata (dimensi, mode, EXIF, DPI), `exif_transpose`, resize bicubic, encode/decode PNG, JPEG, & WebP. | `curator.py`, `audit.py`, `format_bench.py`, `stages.py`, `experiments.py`, `dashboard/app.py` | Kommul |
| `opencv-python-headless` | `>=4.9.0` | Erosi morfologi *Dark Channel Prior*, *Laplacian variance*, konversi ruang warna `RGB -> HSV / CIE Lab / Gray`. *(Memakai varian `headless` agar ringan & bebas error GUI/Qt di server/macOS/Windows).* | `features/optical.py` | Kommul -> PSD |
| `scikit-image` | `>=0.23.0` | Perhitungan objektif **PSNR (dB)** dan **SSIM** untuk benchmark format & eksperimen 3x3 OFAT. | `format_bench.py`, `experiments.py` | Kommul |
| `scipy` | `>=1.13.0` | Pendukung komputasi statistik (korelasi, dendrogram/linkage) & dependensi ilmiah `scikit-learn`/`scikit-image`. | `notebooks/` | PSD |

### C. Pemodelan, Visualisasi & Dashboard (Pengantar Sains Data `52337`)
| Paket | Versi Min. | Fungsi Spesifik di Proyek | Dipakai di Modul | Jalur |
| --- | --- | --- | --- | --- |
| `scikit-learn` | `>=1.5.0` | `SimpleImputer`, `StandardScaler`, `KMeans`, `AgglomerativeClustering`, `Ridge`, `LogisticRegression`, `RandomForest`, Silhouette, RMSE, R2, Macro F1. | `notebooks/02_modeling_psd.ipynb` | PSD |
| `joblib` | `>=1.4.0` | Menyimpan (`dump`) dan memuat (`load`) `outputs/models/model_aqi.joblib` untuk Handoff H5 ke Dashboard. | `notebooks/02_modeling_psd.ipynb`, `dashboard/app.py` | PSD -> Dashboard |
| `matplotlib` | `>=3.8.0` | Ekspor seluruh grafik 300 DPI & panel perbandingan zoom artefak *banding* / *blocking*. | `experiments.py`, `notebooks/` | Kommul & PSD |
| `seaborn` | `>=0.13.0` | Visualisasi EDA (countplot, boxplot, heatmap korelasi Spearman, scatterplot awan). | `notebooks/01_eda_cleaning.ipynb` | PSD |
| `streamlit` | `>=1.35.0` | Prototipe web interaktif unggah foto langit -> peta Dark Channel & estimasi AQI/ISPU. | `dashboard/app.py` | Bersama (Tahap 7) |
| `jupyterlab` & `ipykernel` | `>=4.2.0` / `>=6.29.0` | Menjalankan notebook PSD secara lokal atau via VS Code Jupyter extension. | `notebooks/` | PSD |

### D. Kualitas Kode & Pengujian (Development)
| Paket | Versi Min. | Fungsi Spesifik di Proyek | Dipakai di Modul |
| --- | --- | --- | --- |
| `pytest` | `>=8.2.0` | Runner test alternatif selain `unittest` bawaan Python (`pytest -v`). | `tests/` |
| `ruff` | `>=0.5.0` | Linter & formatter cepat untuk menjaga konsistensi gaya kode Python 5 anggota (`ruff check src tests`). | Seluruh kode Python |

---

## 3. Sumber Data & API Eksternal

1. **Kaggle — Air Pollution Image Dataset from India and Nepal**
   - URL: `https://www.kaggle.com/datasets/adarshrouniyar/air-pollution-image-dataset-from-india-and-nepal`
   - Subfolder dipakai: `Country_wise_Dataset/` (resolusi asli `224 x 224 px`, dikurasi menjadi 600 citra seimbang: `4 kelas x 150`).
   - Status autentikasi: Unduh manual gratis lewat browser (atau opsional via Kaggle CLI + `.env`).
2. **Open-Meteo Historical Weather Archive API**
   - Endpoint: `https://archive-api.open-meteo.com/v1/archive`
   - Variabel diambil: `cloud_cover`, `relative_humidity_2m`, `precipitation`, `temperature_2m`.
   - Status autentikasi: **100% gratis, tanpa API key**, dilengkapi *local JSON caching* di `outputs/logs/open_meteo_cache.json` agar tidak memanggil API berulang kali.
3. **Standar Regulasi ISPU Indonesia**
   - Rujukan: **PermenLHK No. P.14/MENLHK/SETJEN/KUM.1/7/2020** (6 parameter tersedia terbuka: `PM2.5, PM10, SO2, CO, O3, NO2`; parameter `HC` dicatat tidak tersedia terbuka).
   - Implementasi: Pure Python tanpa dependensi eksternal di `src/sky_aqi/features/ispu.py`.

---

## 4. Catatan Kompatibilitas & Troubleshooting Cepat

- **Versi Python Disarankan (`3.11` atau `3.12`):** Jika komputer Anda memakai Python yang terlalu baru (mis. Python `3.15`), sebagian paket biner (`opencv-python-headless`, `scikit-image`, `scipy`) mungkin belum menyediakan *pre-built wheel* sehingga `pip install` akan mencoba kompilasi dari sumber. Solusi paling cepat jika memakai `uv` atau `pyenv`:
  ```bash
  # Contoh memakai uv untuk membuat .venv dengan Python 3.12 secara otomatis:
  uv venv --python 3.12 .venv
  uv pip install --python .venv/bin/python -r requirements.txt
  uv pip install --python .venv/bin/python -e .
  ```
- **Jangan instal `opencv-python` dan `opencv-python-headless` bersamaan:** Cukup pakai `opencv-python-headless` sesuai `requirements.txt` agar tidak bentrok dengan Streamlit/Jupyter.
- **Aturan Wajib Virtual Environment:** Selalu aktifkan `.venv` (`.venv/bin/pip` atau `.venv/bin/python`) dan **jangan pernah menjalankan `pip install` secara global**.
