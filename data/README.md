# data

Penyimpanan galeri katalog lokal milik toko. Persisted volume, bukan bagian dari image
Docker, isinya spesifik per instalasi (per warung) dan tidak di-commit ke git.

## Isi

```
catalog/
  vectors.npy   embedding tiap produk yang sudah di-onboard, satu baris per produk
  meta.json     nama produk sejajar indeks dengan vectors.npy
```

Kedua file dibuat otomatis oleh `backend/app/catalog.py` saat produk pertama didaftarkan
lewat `POST /onboard`. Folder ini kosong saat clone pertama kali, itu wajar.

## Cara reset katalog

Hapus isi `data/catalog/` (bukan foldernya sendiri) lalu restart backend. Katalog akan
mulai kosong lagi, semua produk perlu didaftarkan ulang lewat tab "Daftarkan Produk Baru"
di frontend.

Implementasi sengaja sederhana: numpy array plus JSON metadata, tanpa vector database
eksternal, sesuai batasan MVP di `CLAUDE.md`.
