# WarungVision

Digitizing grocery store (warung) inventory from a phone camera photo, no barcodes involved.
Category: Smart Commerce, AIC COMPFEST 18.

## Architecture

Product detection (YOLOv8, fine-tuned on SKU-110K) -> crop -> embedding (encoder fine-tuned
on RPC) -> nearest-neighbor search against the store's own local vector catalog.
A new product only needs to be registered through one photo (`POST /onboard`), no retraining
required.

This is a **Detection + Embedding Retrieval** system, not a closed-set classifier: the model
never predicts from a fixed list of product classes, so a brand-new product can be recognized
after a single onboarding photo. See `docs/METODOLOGI.md` for full methodology detail.

## Running locally

Prerequisites: Docker and Docker Compose installed.

1. Download the model weights trained on Kaggle:
   - `detector.pt` -> place at `models/detector.pt`
   - `encoder/` folder (encoder config + weights) -> place at `models/encoder/`

   _(Model weights download link: [FILL IN BEFORE SUBMISSION])_

2. Run:

   ```bash
   docker compose up --build
   ```

3. Open:
   - Frontend (Streamlit): http://localhost:8501
   - Backend API docs: http://localhost:8000/docs

4. Usage flow:
   - "Daftarkan Produk Baru" tab -> photograph one product -> name it -> register it to the catalog.
   - "Pindai Produk" tab -> upload a shelf/product photo -> view the result table.

## Project structure

```
backend/    FastAPI service, synchronous core inference
frontend/   Streamlit, minimal UI
models/     model weights (not committed to git, see .gitignore; download separately)
data/       local catalog gallery (persisted volume, per-store runtime state)
docs/       methodology docs and competition reference material
notebooks/  Kaggle training notebooks (reference only, not run by docker-compose)
```

Each top-level folder has its own `README.md` with more detail on its contents.

## MVP scope (per the AIC COMPFEST 18 rulebook)

This repo deliberately excludes analytics dashboards, authentication, background jobs, and
automatic model tuning. All of that is out of scope for the qualifying-round MVP.
