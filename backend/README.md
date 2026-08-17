# backend

FastAPI service for WarungVision. Fully synchronous processing: one request in, one
response out, no queue or background process.

## Contents

```
app/
  main.py       POST /recognize, POST /onboard, GET /health endpoints
  detector.py   product bounding-box detection (YOLOv8, class-agnostic, fine-tuned on SKU-110K)
  embedder.py   turns a product crop into an embedding vector (DINOv2-Small, fine-tuned on RPC)
  catalog.py    local vector gallery (numpy + JSON), cosine-similarity search
  schemas.py    Pydantic request/response models
entrypoint.sh   auto-fetches model weights from Hugging Face Hub on first start if
                models/ is empty, then execs uvicorn (see models/README.md)
Dockerfile
requirements.txt
```

## `POST /recognize` flow

1. Receive a photo from the frontend.
2. `detector.detect_products()`: detect product bounding boxes, produce one crop per box.
3. `embedder.embed_batch()`: embed all crops from the photo in one batched pass (chunks of
   32), not one forward pass per crop, a crowded shelf photo can hold 50-150+ detections and
   embedding those one at a time on CPU was slow enough to exceed the frontend's timeout.
4. `catalog.search()`: find the nearest neighbor in the gallery per crop, apply
   `SIMILARITY_THRESHOLD`.
5. Return the result table: product name (or "Belum dikenal" / "unrecognized"), confidence, bbox.

`POST /onboard` registers a single new product photo into the gallery without retraining the
model. It runs the same detect-then-crop step as `/recognize` first, so the stored gallery
vector comes from the same kind of input (a tight product crop) a future query will produce.
If the detector finds nothing on the onboarding photo (a close-up single-product photo looks
different from SKU-110K's multi-product shelf training images, so this happens), it falls
back to embedding the full photo rather than blocking registration.

## Configuration

All model weight paths and thresholds are set through environment variables (see
`docker-compose.yml` at the repo root), never hardcoded in the code:

- `DETECTOR_WEIGHTS_PATH`, `DETECTOR_CONF_THRESHOLD`
- `ENCODER_WEIGHTS_PATH`
- `CATALOG_DIR`, `SIMILARITY_THRESHOLD`
- `HF_REPO_ID`: Hugging Face Hub repo `entrypoint.sh` downloads `detector.pt`/`encoder/` from
  if `models/` is empty. Only read by `entrypoint.sh`, not by the FastAPI app itself.

`SIMILARITY_THRESHOLD` and `DETECTOR_CONF_THRESHOLD` in `docker-compose.yml` are set from
values observed testing one real onboarded product against a real shelf photo, not guessed.
True-match and different-variant-same-brand similarity ranges overlapped in that test (see
commit history), so no threshold here is a clean cutoff, expect both missed matches and
occasional wrong matches between visually similar variants of the same product line.

## Running

Via `docker compose up --build` from the repo root, weights are fetched automatically (see
`models/README.md`). For local development without Docker (e.g. `uvicorn app.main:app
--reload`), `entrypoint.sh` never runs, so `DETECTOR_WEIGHTS_PATH`, `ENCODER_WEIGHTS_PATH`,
`CATALOG_DIR`, and the two threshold variables above must be exported manually in that shell
session, and the model weights must already exist at those paths, `entrypoint.sh`'s
auto-download only happens inside the Docker image.

## Deliberately-kept limitations

No authentication, no routes beyond the three endpoints above, no training loop inside
this container. See `CLAUDE.md` at the repo root for the full rationale.
