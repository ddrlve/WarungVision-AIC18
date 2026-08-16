# notebooks

Notebook training yang dijalankan di Kaggle (GPU), bukan bagian dari runtime aplikasi.
`docker-compose up` tidak menyentuh folder ini sama sekali, backend hanya memuat bobot
hasil ekspor notebook (lihat `models/README.md`).

## Isi

```
sku-detector.ipynb       fine-tuning YOLOv8 pada SKU-110K untuk deteksi produk class-agnostic,
                          termasuk EDA (distribusi kepadatan box, kelengkapan pasangan citra/label)
                          dan data cleaning (validasi format label) sebelum training

encoder-embedding.ipynb  fine-tuning DINOv2-Small pada RPC lewat metric learning (batch-hard
                          triplet loss) untuk encoder embedding produk, termasuk EDA (distribusi
                          citra per kategori), data cleaning (validasi 1 bbox per citra), split
                          kategori latih/held-out (open-set), dan evaluasi top-1 retrieval
                          accuracy pada kategori yang tak pernah dilatih
```

## Cara pakai: sku-detector.ipynb

1. Unggah notebook ke Kaggle, aktifkan accelerator GPU.
2. Tambahkan dataset `thedatasith/sku110k-annotations` lewat panel "Add Data". Notebook
   mendeteksi path mount-nya secara otomatis, tidak perlu diedit manual.
3. Jalankan seluruh sel secara berurutan.
4. Unduh `detector.pt` dari panel Output, letakkan di `models/detector.pt` pada repo ini.

Dataset ini sudah menyediakan label dalam format YOLO (`images/` sejajar `labels/` per
split), jadi tidak ada langkah konversi CSV terpisah.

## Cara pakai: encoder-embedding.ipynb

1. Unggah notebook ke Kaggle, aktifkan accelerator GPU dan Internet On (perlu untuk mengunduh
   bobot pretrained `facebook/dinov2-small` dari Hugging Face).
2. Tambahkan dataset `diyer22/retail-product-checkout-dataset` lewat panel "Add Data". Notebook
   mendeteksi path mount-nya secara otomatis lewat pencarian `instances_train2019.json`.
3. Jalankan seluruh sel secara berurutan. Hanya `train2019/` (citra exemplar satu-produk) dan
   `instances_train2019.json` yang dipakai, `val2019/`/`test2019/` (citra checkout multi-produk)
   tidak diperlukan.
4. Unduh folder `encoder/` dari panel Output, letakkan di `models/encoder/` pada repo ini.

Notebook ini mengevaluasi generalisasi ke produk baru dengan cara menyisihkan sebagian
kategori RPC sama sekali dari training (`N_VAL_CATEGORIES`), lalu mengukur top-1 retrieval
accuracy khusus pada kategori yang belum pernah dilihat model, meniru skenario onboarding
satu foto produk baru tanpa retraining.
