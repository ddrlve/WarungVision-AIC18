# WarungVision

Digitizing grocery store (warung) inventory from a phone camera photo, no barcodes involved.
Category: Smart Commerce, AIC COMPFEST 18.

## Architecture

Product detection (YOLOv8, fine-tuned on SKU-110K) -> crop -> embedding (DINOv2-Small,
fine-tuned on RPC via metric learning) -> nearest-neighbor search against the store's own
local vector catalog. A new product only needs to be registered through one photo
(`POST /onboard`), no retraining required.

This is a **Detection + Embedding Retrieval** system, not a closed-set classifier: the model
never predicts from a fixed list of product classes, so a brand-new product can be recognized
after a single onboarding photo. See `docs/METODOLOGI.md` for full methodology detail.

```
Input photo
  -> Detector (YOLOv8, fine-tuned on SKU-110K)      candidate product boxes
  -> crop each box
  -> Encoder (DINOv2-Small, fine-tuned on RPC)       embedding vector per crop
  -> cosine similarity search vs. local catalog gallery
  -> threshold -> {product name, confidence} or {status: "belum dikenal"}
  -> result table to the frontend
```

## Model weights

Trained on Kaggle (see `notebooks/`), hosted on Hugging Face Hub, not committed to this repo
(large binary files, see `.gitignore`):

**[huggingface.co/ddrlvee/WarungVisionWeights](https://huggingface.co/ddrlvee/WarungVisionWeights)**

`docker compose up` downloads them from there automatically on first run, no manual step. See
`models/README.md` for details and the manual-placement alternative.

## References and datasets

| Component | Base / dataset | Source |
|---|---|---|
| Detector | YOLOv8 (Ultralytics) | [github.com/ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) |
| Detector training data | SKU-110K (Goldman et al., CVPR 2019, *Precise Detection in Densely Packed Scenes*) | Paper: [arxiv.org/abs/1904.00853](https://arxiv.org/abs/1904.00853) · Kaggle: [kaggle.com/datasets/thedatasith/sku110k-annotations](https://www.kaggle.com/datasets/thedatasith/sku110k-annotations) |
| Encoder | DINOv2-Small (Meta AI) | [huggingface.co/facebook/dinov2-small](https://huggingface.co/facebook/dinov2-small) · [github.com/facebookresearch/dinov2](https://github.com/facebookresearch/dinov2) |
| Encoder training data | RPC - Retail Product Checkout Dataset (Wei et al., *RPC: A Large-Scale Retail Product Checkout Dataset*) | Paper: [arxiv.org/abs/1901.07249](https://arxiv.org/abs/1901.07249) · Kaggle: [kaggle.com/datasets/diyer22/retail-product-checkout-dataset](https://www.kaggle.com/datasets/diyer22/retail-product-checkout-dataset) |

Kaggle notebooks actually run to produce the weights linked above (source for `notebooks/`,
kept in sync with the `.ipynb` files in this repo):

- Detector: [kaggle.com/code/dianlestari187/sku-detector](https://www.kaggle.com/code/dianlestari187/sku-detector)
- Encoder: [kaggle.com/code/dianlestari187/encoder-embedding](https://www.kaggle.com/code/dianlestari187/encoder-embedding)

Full methodology and dataset rationale (why two separate datasets, why metric learning instead
of closed-set classification): `docs/METODOLOGI.md`.

## Running locally

Prerequisites: Docker, Docker Compose, and an internet connection (used once to pull the
trained model weights from Hugging Face Hub).

1. Run:

   ```bash
   docker compose up --build
   ```

   On first run, the backend container downloads `detector.pt` and the `encoder/` checkpoint
   from the Hugging Face Hub repo above (`HF_REPO_ID` in `docker-compose.yml`), no manual
   download or file placement needed. See `models/README.md` for how this works, and for the
   manual placement option if you'd rather not rely on the auto-download.

2. Open:
   - Frontend (Streamlit): http://localhost:8501
   - Backend API docs: http://localhost:8000/docs

3. Usage flow:
   - "Daftarkan Produk Baru" tab -> photograph one product -> name it -> register it to the catalog.
   - "Pindai Produk" tab -> upload a shelf/product photo -> view the result table.

## Project structure

```
warungvision/
├── backend/                      FastAPI service, synchronous core inference
│   ├── app/
│   │   ├── main.py               POST /recognize, POST /onboard, GET /health
│   │   ├── detector.py           YOLOv8 wrapper: class-agnostic product-box detection
│   │   ├── embedder.py           DINOv2-Small wrapper: crop -> embedding vector
│   │   ├── catalog.py            local vector gallery (numpy + JSON), cosine search
│   │   └── schemas.py            Pydantic request/response models
│   ├── entrypoint.sh             auto-fetches model weights from Hugging Face Hub, then starts uvicorn
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                     Streamlit, single-file minimal UI
│   ├── streamlit_app.py          two tabs: "Pindai Produk", "Daftarkan Produk Baru"
│   ├── Dockerfile
│   └── requirements.txt
├── models/                       model weights (gitignored, auto-downloaded from Hugging Face Hub)
│   ├── detector.pt
│   └── encoder/
├── data/
│   └── catalog/                  local vector gallery, persisted volume, per-store runtime state
├── notebooks/                    Kaggle training notebooks (reference only, not run by docker-compose)
│   ├── sku-detector.ipynb        fine-tunes YOLOv8 on SKU-110K
│   └── encoder-embedding.ipynb   fine-tunes DINOv2-Small on RPC via metric learning
├── docs/
│   └── METODOLOGI.md             dataset strategy, model development flow, code integration flow
├── docker-compose.yml
├── README.md
└── .gitignore
```

Each top-level folder has its own `README.md` with more detail on its contents.

## MVP scope (per the AIC COMPFEST 18 rulebook)

This repository deliberately excludes analytics dashboards, authentication, background jobs, and
automatic model tuning. All of that is out of scope for the qualifying-round MVP.
