"""WarungVision, Streamlit frontend (MVP).

Deliberately minimal per AIC MVP scope: two actions only.
  1. Onboard a product photo into the local catalog.
  2. Upload a photo to recognize products against the catalog.
No dashboard, no auth, no history page.
"""
import os

import pandas as pd
import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://backend:8000")

st.set_page_config(page_title="WarungVision")
st.title("WarungVision")
st.caption("Digitalisasi inventaris warung lewat foto, tanpa barcode.")

tab_recognize, tab_onboard = st.tabs(["Pindai Produk", "Daftarkan Produk Baru"])

with tab_recognize:
    st.subheader("Pindai Produk")
    photo = st.file_uploader("Ambil/unggah foto rak atau produk", type=["jpg", "jpeg", "png"])

    if photo is not None:
        st.image(photo, caption="Foto masukan", width=300)

        if st.button("Pindai", type="primary"):
            with st.spinner("Memproses..."):
                files = {"file": (photo.name, photo.getvalue(), photo.type)}
                # A crowded shelf photo can hold many detections; even
                # batched, CPU inference for all of them can take a while.
                response = requests.post(f"{API_URL}/recognize", files=files, timeout=180)

            if response.ok:
                data = response.json()
                items = data["items"]
                if not items:
                    st.warning("Tidak ada produk terdeteksi pada foto ini.")
                else:
                    df = pd.DataFrame(items)[["product_name", "confidence", "is_known"]]
                    df.columns = ["Nama Produk", "Kepercayaan", "Dikenali"]
                    st.dataframe(df, use_container_width=True)
                    if data["unknown_count"] > 0:
                        st.info(
                            f"{data['unknown_count']} objek terdeteksi tapi belum ada di katalog. "
                            "Daftarkan lewat tab 'Daftarkan Produk Baru'."
                        )
            else:
                st.error(f"Gagal memproses: {response.status_code} {response.text}")

with tab_onboard:
    st.subheader("Daftarkan Produk Baru")
    product_name = st.text_input("Nama produk")
    onboard_photo = st.file_uploader(
        "Foto satu produk (tanpa produk lain di sekitarnya)",
        type=["jpg", "jpeg", "png"],
        key="onboard_uploader",
    )

    if st.button("Daftarkan ke Katalog"):
        if not product_name or onboard_photo is None:
            st.warning("Isi nama produk dan unggah foto terlebih dahulu.")
        else:
            with st.spinner("Mendaftarkan..."):
                files = {"file": (onboard_photo.name, onboard_photo.getvalue(), onboard_photo.type)}
                data = {"product_name": product_name}
                response = requests.post(f"{API_URL}/onboard", files=files, data=data, timeout=60)

            if response.ok:
                st.success(f"'{product_name}' berhasil didaftarkan ke katalog.")
            else:
                st.error(f"Gagal mendaftarkan: {response.status_code} {response.text}")
