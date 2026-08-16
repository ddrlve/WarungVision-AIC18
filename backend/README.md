# backend

Layanan FastAPI untuk WarungVision. Pemrosesan sinkron sepenuhnya: satu request masuk, satu
response keluar, tanpa antrean atau proses latar belakang.

## Isi

```
app/
  main.py       endpoint POST /recognize, POST /onboard, GET /health
  detector.py   deteksi kotak produk (YOLOv8, class-agnostic, fine-tuned SKU-110K)
  embedder.py   ubah crop produk jadi vektor embedding (CLIP/DINOv2, fine-tuned RPC)
  catalog.py    galeri vektor lokal (numpy + JSON), pencarian cosine similarity
  schemas.py    model request/response Pydantic
Dockerfile
requirements.txt
```

## Alur `POST /recognize`

1. Terima foto dari frontend.
2. `detector.detect_products()`: deteksi bounding box produk, hasilkan crop per box.
3. `embedder.embed()`: ubah tiap crop jadi vektor embedding ternormalisasi.
4. `catalog.search()`: cari tetangga terdekat di galeri, terapkan `SIMILARITY_THRESHOLD`.
5. Kembalikan tabel hasil: nama produk (atau "Belum dikenal"), confidence, bbox.

`POST /onboard` mendaftarkan satu foto produk baru ke galeri tanpa training ulang model.

## Konfigurasi

Semua path bobot model dan threshold diatur lewat environment variable (lihat
`docker-compose.yml` di root repo), bukan hardcoded di kode:

- `DETECTOR_WEIGHTS_PATH`, `DETECTOR_CONF_THRESHOLD`
- `ENCODER_WEIGHTS_PATH`
- `CATALOG_DIR`, `SIMILARITY_THRESHOLD`

## Menjalankan

Lewat `docker compose up --build` dari root repo. Untuk development lokal tanpa Docker,
bobot model harus tetap tersedia di path yang sama dengan environment variable di atas.

## Batasan yang sengaja dijaga

Tidak ada otentikasi, tidak ada route tambahan di luar tiga endpoint di atas, tidak ada
training loop di dalam container ini. Lihat `CLAUDE.md` di root repo untuk alasan lengkap.
