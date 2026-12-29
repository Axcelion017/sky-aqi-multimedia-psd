"""Prototipe Dashboard Estimasi AQI Berbasis Foto Langit (Tahap 7 — Kommul & PSD).

Menampilkan:
- Unggah foto langit (termasuk uji out-of-domain foto HP Indonesia),
- Peta Dark Channel Prior & 7 fitur optik kabut (jembatan Kommul -> PSD),
- Estimasi kategori AQI / ISPU (menggunakan model_aqi.joblib bila tersedia),
- Rekomendasi aktivitas luar ruang (SDG 3.9 & PermenLHK No. 14/2020) serta batasan sistem.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from sky_aqi.features.optical import SkyOpticalFeatureExtractor, compute_dark_channel_map

GUIDANCE_MAP = {
    "Good": "Kualitas udara indikatif baik. Aktivitas luar ruang dan olahraga aman dilakukan secara normal.",
    "Moderate": "Kualitas udara indikatif sedang. Kelompok sensitif (asma/ISPA) disarankan memantau gejala saat beraktivitas lama di luar.",
    "Unhealthy": "Kualitas udara indikatif tidak sehat. Kurangi olahraga berat di luar ruang dan gunakan masker pelindung partikulat (KN95/N95).",
    "Severe": "Kualitas udara indikatif sangat tidak sehat hingga berbahaya. Hindari aktivitas luar ruang yang tidak perlu dan gunakan masker N95 serta penyaring udara dalam ruang.",
}


def main() -> None:
    st.set_page_config(
        page_title="Sky-AQI | Estimasi Indikatif Kualitas Udara",
        layout="wide",
    )
    st.title("Sky-AQI — Estimasi Indikatif Kualitas Udara Berbasis Citra Langit")
    st.caption(
        "Final Project Terintegrasi Komputasi Multimedia (21307) & Pengantar Sains Data (52337) "
        "• S1 Ilmu Komputer, Universitas Pertamina • SDG 3.9 & SDG 11.6"
    )

    model_path = ROOT / "outputs" / "models" / "model_aqi.joblib"
    model_bundle = None
    if model_path.exists():
        import joblib

        model_bundle = joblib.load(model_path)

    uploaded = st.file_uploader(
        "Unggah Foto Langit / Cakrawala (JPG, PNG, WebP)",
        type=["jpg", "jpeg", "png", "webp"],
    )

    if uploaded is None:
        st.info(
            "Unggah foto langit siang hari yang menampilkan cakrawala (misalnya dari folder "
            "`data/indo_oob_test/` atau split test Kaggle) untuk melihat ekstraksi fitur optik "
            "Dark Channel Prior dan estimasi indikatif kualitas udara."
        )
        return

    with Image.open(uploaded) as raw_im:
        rgb_im = ImageOps.exif_transpose(raw_im).convert("RGB").resize(
            (224, 224), resample=Image.Resampling.BICUBIC
        )
        rgb_arr = np.asarray(rgb_im, dtype=np.uint8)

    extractor = SkyOpticalFeatureExtractor(patch_size=15, fft_radius_ratio=0.25)
    feats = extractor.extract(rgb_arr)
    dark_map = compute_dark_channel_map(rgb_arr, patch_size=15)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Citra Input Terstandar (224 x 224 RGB)")
        st.image(rgb_arr, use_container_width=True)
    with col2:
        st.subheader("Peta Sinyal Kabut (Dark Channel Prior)")
        st.image((dark_map * 255).astype(np.uint8), use_container_width=True, clamp=True)

    st.subheader("Fitur Optik Hasil Ekstraksi (Titik Serah Tahap 4)")
    st.dataframe(pd.DataFrame([feats]), use_container_width=True, hide_index=True)

    st.subheader("Estimasi Indikatif & Rekomendasi Kesehatan (SDG 3.9)")
    if model_bundle is not None:
        cols = model_bundle["feature_columns"]
        pred_class = str(model_bundle["model"].predict(pd.DataFrame([feats])[cols])[0])
        st.metric("Prediksi Kategori AQI", pred_class)
        st.write(GUIDANCE_MAP.get(pred_class, "Pantau pembaruan data SPKU/BMKG setempat."))
    else:
        st.warning(
            "Model terlatih (`outputs/models/model_aqi.joblib`) belum tersedia — berjalan dalam "
            "Diagnostic Mode. Jalankan `notebooks/02_modeling_psd.ipynb` untuk mengaktifkan prediksi otomatis."
        )
        st.metric("Indeks Kabut Optik (Dark Channel Mean)", f"{feats['dark_channel_mean']:.3f}")

    st.divider()
    st.caption(
        "Batasan Transparan: Estimasi berbasis citra langit bersifat indikatif dan tidak menggantikan "
        "sensor kalibrasi resmi SPKU/BMKG. Kondisi mendung tebal, hujan, kelembapan tinggi, atau polutan "
        "gas tak kasatmata (O3, CO, SO2) dapat menyebabkan deviasi prediksi."
    )


if __name__ == "__main__":
    main()
