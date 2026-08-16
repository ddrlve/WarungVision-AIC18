# WarungVision

Digitalisasi inventaris warung/toko kelontong lewat foto kamera HP tanpa barcode.
Kategori: Smart Commerce, AIC COMPFEST 18.

## Arsitektur

Deteksi produk (YOLOv8, fine-tuned SKU-110K) → crop → embedding (encoder fine-tuned
di RPC) → pencarian tetangga terdekat terhadap katalog vektor lokal milik toko.
Produk baru cukup didaftarkan lewat satu foto (`/onboard`), tanpa training ulang.

Detail metodologi lengkap: lihat `docs/METODOLOGI.md`.

## Menjalankan secara lokal

Prasyarat: Docker dan Docker Compose terpasang.

1. Unduh bobot model hasil training dari Kaggle:
   - `detector.pt` → letakkan di `models/detector.pt`
   - folder `encoder/` (config + weights encoder) → letakkan di `models/encoder/`

   _(Link download bobot model: [ISI DI SINI sebelum submit])_

2. Jalankan:

   ```bash
   docker compose up --build
   ```

3. Buka:
   - Frontend (Streamlit): http://localhost:8501
   - Backend API docs: http://localhost:8000/docs

4. Alur pemakaian:
   - Tab "Daftarkan Produk Baru" → foto 1 produk → beri nama → daftarkan ke katalog.
   - Tab "Pindai Produk" → unggah foto rak/produk → lihat tabel hasil.

## Struktur Proyek

```
backend/    FastAPI, core inference sinkron
frontend/   Streamlit, UI minimalis
models/     bobot model (tidak di-commit ke git, lihat .gitignore)
data/       galeri katalog lokal (persisted volume)
docs/       dokumentasi metodologi
notebooks/  notebook training Kaggle (referensi, tidak dijalankan oleh docker-compose)
```

Setiap folder punya `README.md` sendiri yang menjelaskan isinya lebih detail.

## Batasan MVP (sesuai Rulebook AIC COMPFEST 18)

Repo ini sengaja tidak menyertakan dashboard analitik, sistem otentikasi, background
jobs, atau auto-tuning model. Semua itu di luar ruang lingkup MVP tahap penyisihan.
