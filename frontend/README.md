# frontend

UI Streamlit satu file untuk WarungVision. Hanya dua alur interaksi: pindai produk dan
daftarkan produk baru ke katalog. Tidak ada dashboard, riwayat, atau halaman tambahan.

## Isi

```
streamlit_app.py   satu file UI, dua tab
Dockerfile
requirements.txt
```

## Tab "Pindai Produk"

Unggah/ambil foto rak atau produk, kirim ke `POST /recognize` di backend, tampilkan hasil
sebagai tabel: nama produk, tingkat kepercayaan, status dikenali/belum.

## Tab "Daftarkan Produk Baru"

Isi nama produk, unggah satu foto produk tunggal, kirim ke `POST /onboard`. Produk langsung
tersedia untuk pencarian berikutnya tanpa training ulang model.

## Konfigurasi

`API_URL` (environment variable, lihat `docker-compose.yml` di root repo) menunjuk ke alamat
backend. Default: `http://backend:8000` saat dijalankan lewat Docker Compose.

## Menjalankan

Lewat `docker compose up --build` dari root repo, lalu buka `http://localhost:8501`.
