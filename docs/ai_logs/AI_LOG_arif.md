# AI Usage Log — Arif Mufti Tharsa

- **Nama Lengkap:** Arif Mufti Tharsa
- **NIM:** `105224041`
- **Peran Utama:** Lead Eksperimen 3x3 Kommul (Bagian C), Pemodelan PSD & QC Teknis
- **Mata Kuliah:** Komputasi Multimedia (`21307`) & Pengantar Sains Data (`52337`)

---

## Catatan Penggunaan AI

| No | Tanggal | Alat AI | Tahap / Bagian (A/B/C/D/PSD) | Tujuan & Ringkasan Prompt | Output AI yang Digunakan | Verifikasi & Modifikasi Pribadi (Wajib) | Bukti (Commit / Berkas) |
| -- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 31 Des 2026 | Claude | Bagian C / Uji 3x3 | Review repo, kode eksperimen 3x3, langkah menjalankan pipeline, draf teks laporan | experiments.py, format_bench.py, draf laporan | Menjalankan unit test (16 OK) dan eksperimen di laptop sendiri; nilai SSIM, PSNR, dan ukuran file sama dengan hasil awal, hanya waktu yang berbeda | experiments.py, outputs/tables, outputs/figures |
| 2 | 31 Des 2026 | Claude | PSD / Pemodelan | Konversi satuan PM, notebook pemodelan, penyebab R² Ridge -5,39, draf hasil di laporan | cpcb.py, 02_modeling_psd.ipynb, draf laporan | Menjalankan notebook di laptop sendiri; mengeluarkan precipitation dari model di 4 tempat lalu menjalankan ulang (R² Ridge menjadi -0,01) | cpcb.py, notebooks/02_modeling_psd.ipynb, outputs/tables |
| 3 | 2 Jan 2027 | Claude | PSD / Integrasi | Review main terbaru, penggabungan kode, persiapan push branch | config, builder.py, experiments.py, cpcb.py, test, 02_modeling_psd.ipynb, CHANGELOG.md | Menjalankan 18 unit test (OK), extract-features, dan notebook di laptop sendiri; memeriksa git status sebelum commit | branch feat/arif-experiments-psd |

---

## Pernyataan Tanggung Jawab Pribadi

Saya menyatakan bahwa seluruh eksperimen 3x3 OFAT, pengukuran PSNR/SSIM, pemodelan PSD (Clustering, Regresi, Klasifikasi, Uji Kompresi, Error Analysis), dan dokumentasi pada bagian yang menjadi tanggung jawab saya telah saya periksa, pahami sepenuhnya, uji secara langsung, dan siap saya pertanggungjawabkan saat presentasi.
