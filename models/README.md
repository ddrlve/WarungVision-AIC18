# models

Bobot model hasil training di Kaggle. Folder ini kosong di git (lihat `.gitignore` di root
repo), file besar didistribusikan lewat link download, bukan lewat commit.

## Yang harus ada di sini sebelum menjalankan backend

```
models/
  detector.pt   bobot YOLOv8 hasil fine-tuning pada SKU-110K (lihat notebooks/)
  encoder/      folder checkpoint encoder embedding (config + weights, fine-tuned pada RPC)
```

## Cara mendapatkan

1. Jalankan atau unduh hasil dari notebook training di `notebooks/`.
2. Unduh artefak dari Kaggle Notebook Output.
3. Letakkan `detector.pt` dan folder `encoder/` persis dengan struktur di atas.

Path folder ini dipetakan ke `/models` di dalam container backend lewat volume mount
read-only di `docker-compose.yml`. Bobot dimuat sekali saat startup dan tidak berubah
selama runtime (lihat `CLAUDE.md` bagian 6 di root repo).
