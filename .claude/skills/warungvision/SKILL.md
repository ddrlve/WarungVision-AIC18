---
name: warungvision
description: Working conventions for the WarungVision repository (AIC COMPFEST 18, Smart Commerce track): a computer-vision grocery inventory system built as Detection plus Embedding Retrieval, not a closed-set classifier. Use this skill whenever making changes inside this repository, including backend (FastAPI), frontend (Streamlit), the Kaggle training notebook, or documentation, and especially before adding any new feature, route, dependency, or file, to check it against the competition's MVP scope rules. Also use it when asked to commit, when unsure which dataset or model powers a component, or when the request sounds like it might add authentication, a dashboard, background jobs, or any infrastructure the MVP explicitly forbids.
---

# WarungVision project conventions

Source of truth for everything in this skill is `CLAUDE.md` (repo root) and
`docs/METODOLOGI.md`. This skill is a working summary for fast orientation. If
this skill and `CLAUDE.md` ever disagree, `CLAUDE.md` wins, and this file should
be corrected to match it.

## What this project is

WarungVision digitizes grocery store (warung) inventory from a phone photo,
with no barcodes involved. The owner photographs products, the system finds
each package, matches it against that store's own catalog, and returns a
result table.

The architecture is mandatory and non-negotiable: **Detection + Embedding
Retrieval**. This is not a closed-set classifier. Never add a softmax
classifier with a hardcoded product class list, that directly contradicts the
product goal, which is recognizing a brand-new product from a single
onboarding photo, without retraining anything.

Inference flow, one synchronous cycle per photo:

```
Input image
  -> Detector (YOLOv8, fine-tuned on SKU-110K) -> candidate bounding boxes
  -> crop each box
  -> Encoder (CLIP/DINOv2, fine-tuned on RPC via metric learning) -> embedding per crop
  -> cosine similarity search against the local catalog gallery
  -> threshold -> {match: product name, confidence} or {status: unrecognized}
  -> result table to the frontend
```

## MVP scope: what is forbidden vs required

This is a qualifying-round hard requirement (AIC Rulebook, "Ketentuan Batasan
Ruang Lingkup MVP"), not a style preference. When unsure whether a feature is
in scope, the default answer is no.

Forbidden in this repo:
- Advanced analytics dashboards, usage history pages
- Any authentication or login system (no user accounts, sessions, JWT)
- Background jobs, task queues, automated logging pipelines
- Distributed database infrastructure (local file-based vector storage only,
  such as a FAISS index or `.npy`/SQLite)
- Automatic model update or auto-tuning systems
- Bulk testing scripts shipped as a product feature
- Automated feedback loops that modify the model

Required:
- Frontend: exactly one core interaction flow, upload/take a photo, show the
  result. Nothing more.
- Backend: synchronous processing, one request in, one response out, done.
- `docker-compose up` runs the whole system with no extra manual steps.
- A clear `README.md` setup guide, judges will run this locally.
- Model weights are static during the demo: trained on Kaggle, loaded as-is,
  never changed at runtime.

Before adding any route, dependency, or file, check it against this list
first.

## Repo map

```
backend/
  app/
    main.py        FastAPI app. Only POST /recognize, POST /onboard, GET /health.
    detector.py     ProductDetector.detect_products(): YOLOv8 wrapper, returns
                    bbox + confidence + crop per detection, class-agnostic
    embedder.py     ProductEmbedder.embed(): crop -> normalized vector
    catalog.py      CatalogGallery: numpy + JSON local vector store, cosine search
    schemas.py      Pydantic request/response models
  Dockerfile, requirements.txt, README.md
frontend/
  streamlit_app.py  single file, two tabs: Pindai Produk, Daftarkan Produk Baru
  Dockerfile, requirements.txt, README.md
models/             detector.pt and encoder/ weights, gitignored, see models/README.md
data/catalog/        vectors.npy + meta.json, per-store runtime state, gitignored
notebooks/
  sku-detector.ipynb Kaggle training notebook for the detector (YOLOv8 on SKU-110K):
                      EDA, label validation, training, evaluation, export
  encoder-embedding.ipynb Kaggle training notebook for the encoder (DINOv2-Small on
                      RPC, batch-hard triplet loss): EDA, label validation, open-set
                      category split, training with held-out retrieval eval, export
docs/
  METODOLOGI.md      dataset and methodology detail, read before touching architecture
docker-compose.yml, README.md, CLAUDE.md
```

Each top-level folder has its own `README.md`, read it before making changes
inside that folder.

## Commit convention

Every commit must use Conventional Commits: `feat: ...`, `fix: ...`,
`refactor: ...`. Never write a generic message like "update files" or "wip".
This is graded by the competition judges, not just a preference.

## Code conventions

- Python 3.11, type hints required on public functions.
- FastAPI: only `POST /recognize`, `POST /onboard`, and `GET /health` (for the
  Docker healthcheck). Do not add more routes.
- Streamlit: stays a single `streamlit_app.py` file, never split into a
  multi-page app.
- Model weights load once at startup (FastAPI startup event), never per
  request.
- Configuration (model paths, similarity threshold) comes from environment
  variables set in `docker-compose.yml`, never hardcoded.
- Catalog gallery stays the simplest thing that works: numpy array plus JSON
  metadata, or FAISS `IndexFlatIP` if that ever becomes necessary. No external
  vector database.

## Training workflow

Training happens on Kaggle (GPU), never inside this repo or the backend
container. The backend only performs inference.

1. Run `notebooks/sku-detector.ipynb` on Kaggle with the GPU accelerator on
   and the `thedatasith/sku110k-annotations` dataset added.
2. Download the exported `detector.pt`, place it at `models/detector.pt`.
3. Run `notebooks/encoder-embedding.ipynb` on Kaggle with the GPU accelerator
   and Internet on, and the `diyer22/retail-product-checkout-dataset` dataset
   added. It fine-tunes DINOv2-Small with batch-hard triplet loss, following
   `docs/METODOLOGI.md` section 3.1.2, and evaluates top-1 retrieval accuracy
   on RPC categories held out entirely from training (open-set, not seen
   during fine-tuning) to approximate real onboarding of an unseen product.
4. Download the exported `encoder/` folder, place it at `models/encoder/`.
5. `models/` is gitignored, large weight files never get committed. The
   README explains how a judge downloads and places them manually.

## Writing style for this repo

Established in this session and expected to continue:
- No em dash (—) or en dash (–) in code comments, docstrings, or
  documentation. Use a period, comma, or parentheses instead. Arrows (`->` or
  `→`) are fine for pipeline diagrams, those are not the issue, prose
  punctuation dashes are.
- No emoji anywhere in code or docs unless the user explicitly asks for one.
- Keep comments to the why, not the what. Well-named functions and variables
  should make the what obvious on their own.
- `CLAUDE.md` itself is the user's own governing instructions file. Do not
  rewrite its prose style on your own initiative, even to apply the rules
  above, flag inconsistencies to the user instead and let them decide.
