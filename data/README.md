# Folder `data/` — Panduan Data Mentah, Manifest & Uji Out-of-Domain

**Pemilik Utama:** Michael Alexander Newton (`1052224017`) | **Kontributor QC:** Razqa (`105224044`)

## Isi Folder & Status Git

| Subfolder / Berkas | Deskripsi | Di-commit ke Git? |
| --- | --- | --- |
| `dataset_manifest.csv` | Daftar resmi **12.240 citra penuh** (`image_id`, `rel_path`, `city`, `datetime_iso`, `pm25_ugm3`..`no2_ugm3`, `aqi_orig`, `aqi_class_6`, `aqi_class_4`, `split`: `train=8.431 / val=1.811 / test=1.998`). | **YA (Wajib)** |
| `raw_all/` | Seluruh **12.240 citra mentah** `224 x 224 px` dari Kaggle (`199,18 MB`, 8 kota, 0 data terbuang). | **TIDAK (`.gitignore`)** |
| `processed/` | Keluaran pipeline 5 tahap terbagi `train/`, `val/`, `test/`. | **TIDAK (`.gitignore`)** |
| `indo_oob_test/` | 5–10 foto langit HP Indonesia dari anggota tim untuk demo *out-of-domain* di Dashboard. | **YA (kecil < 5 MB)** |

## Aturan Ketat (Guardrails)
1. **`raw_all/` bersifat READ-ONLY.** Dilarang menulis, menimpa, atau menghapus citra mentah; `guardrails.assert_not_in_raw_dir()` otomatis melempar `ReadOnlyDataError` jika ada skrip yang mencoba menulis ke sini.
2. **Jangan campur `indo_oob_test/` ke data latih.** Foto HP Indonesia hanya digunakan sebagai uji eksternal saat demo dashboard untuk mengevaluasi *domain shift* secara transparan.
3. **Sumber Resmi Kaggle:** Unduh arsip dari `https://www.kaggle.com/datasets/adarshrouniyar/air-pollution-image-dataset-from-india-and-nepal`, lalu arahkan `--source-dir` ke `Combined_Dataset/IND_and_NEP` dan `--metadata-csv` ke `Combined_Dataset/IND_and_Nep_AQI_Dataset.csv`:
   ```bash
   .venv/bin/python -m sky_aqi.cli curate \
     --config config.yaml \
     --source-dir "<path>/Combined_Dataset/IND_and_NEP" \
     --metadata-csv "<path>/Combined_Dataset/IND_and_Nep_AQI_Dataset.csv"
   ```
