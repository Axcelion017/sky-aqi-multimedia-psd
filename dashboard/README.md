# Folder `dashboard/` — Prototipe Dashboard Estimasi AQI (Tahap 7)

**Pemilik Utama:** Michael Alexander Newton (`1052224017`) | **Kontributor Model:** Arif Mufti Tharsa (`105224041`)

## Cara Menjalankan Dashboard
Pastikan virtual environment aktif dan paket lokal sudah terinstal (`pip install -e .`), lalu jalankan dari root repositori:

```bash
streamlit run dashboard/app.py
```

## Fitur Utama Dashboard
1. **Unggah Foto Langit (Live Demo):** Mendukung foto langit dari dataset maupun foto HP Indonesia (`data/indo_oob_test/`).
2. **Visualisasi Sinyal Optik (Jembatan Kommul -> PSD):** Menampilkan citra asli `224x224`, peta *Dark Channel Prior*, dan tabel 7 fitur optik kabut secara langsung.
3. **Estimasi Indikatif AQI / ISPU:** Jika `outputs/models/model_aqi.joblib` sudah tersedia (Handoff H5), dashboard memakai model terlatih; jika belum, dashboard tetap berjalan dalam *Diagnostic Mode* (menampilkan fitur optik + indeks kabut indikatif) dengan peringatan transparan.
4. **Saran Kesehatan (SDG 3.9) & Transparansi Batasan:** Menampilkan anjuran aktivitas luar ruang berdasarkan kategori ISPU PermenLHK No. 14/2020 & WHO serta peringatan kondisi *false positive* (mendung, hujan, polutan gas tak kasatmata).
