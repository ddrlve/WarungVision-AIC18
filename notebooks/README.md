# notebooks

Training notebooks meant to run on Kaggle (GPU), not part of the application runtime.
`docker-compose up` never touches this folder; the backend only loads the weights exported
from these notebooks (see `models/README.md`).

## Contents

```
sku-detector.ipynb       fine-tunes YOLOv8 on SKU-110K for class-agnostic product detection,
                          including EDA (box-density distribution, image/label pair
                          completeness) and data cleaning (label format validation) before
                          training

encoder-embedding.ipynb  fine-tunes DINOv2-Small on RPC via metric learning (batch-hard
                          triplet loss) for the product embedding encoder, including EDA
                          (image count per category), data cleaning (one-bbox-per-image
                          validation), a train/held-out category split (open-set), and
                          top-1 retrieval accuracy evaluation on categories never seen
                          during training
```

## How to use: sku-detector.ipynb

1. Upload the notebook to Kaggle, enable the GPU accelerator.
2. Add the `thedatasith/sku110k-annotations` dataset via the "Add Data" panel. The notebook
   detects its mount path automatically, no manual editing needed.
3. Run all cells in order.
4. Download `detector.pt` from the Output panel, place it at `models/detector.pt` in this repo.

This dataset already ships labels in YOLO format (`images/` alongside `labels/` per split),
so there's no separate CSV conversion step.

## How to use: encoder-embedding.ipynb

1. Upload the notebook to Kaggle, enable the GPU accelerator and Internet On (needed to
   download the pretrained `facebook/dinov2-small` weights from Hugging Face).
2. Add the `diyer22/retail-product-checkout-dataset` dataset via the "Add Data" panel. The
   notebook detects its mount path automatically by locating `instances_train2019.json`.
3. Run all cells in order. Only `train2019/` (single-product exemplar images) and
   `instances_train2019.json` are used; `val2019/`/`test2019/` (multi-product checkout
   images) are not needed.
4. Download the `encoder/` folder from the Output panel, place it at `models/encoder/` in
   this repo.

This notebook evaluates generalization to unseen products by holding out a subset of RPC
categories entirely from training (`N_VAL_CATEGORIES`), then measuring top-1 retrieval
accuracy specifically on the categories the model never saw, mirroring the real one-photo
onboarding scenario for a new product without retraining.
