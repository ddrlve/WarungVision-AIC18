# backend

FastAPI service for WarungVision. Fully synchronous processing: one request in, one
response out, no queue or background process.

## Contents

```
app/
  main.py       POST /recognize, POST /onboard, GET /health endpoints
  detector.py   product bounding-box detection (YOLOv8, class-agnostic, fine-tuned on SKU-110K)
  embedder.py   turns a product crop into an embedding vector (CLIP/DINOv2, fine-tuned on RPC)
  catalog.py    local vector gallery (numpy + JSON), cosine-similarity search
  schemas.py    Pydantic request/response models
Dockerfile
requirements.txt
```

## `POST /recognize` flow

1. Receive a photo from the frontend.
2. `detector.detect_products()`: detect product bounding boxes, produce one crop per box.
3. `embedder.embed()`: turn each crop into a normalized embedding vector.
4. `catalog.search()`: find the nearest neighbor in the gallery, apply `SIMILARITY_THRESHOLD`.
5. Return the result table: product name (or "Belum dikenal" / "unrecognized"), confidence, bbox.

`POST /onboard` registers a single new product photo into the gallery without retraining
the model.

## Configuration

All model weight paths and thresholds are set through environment variables (see
`docker-compose.yml` at the repo root), never hardcoded in the code:

- `DETECTOR_WEIGHTS_PATH`, `DETECTOR_CONF_THRESHOLD`
- `ENCODER_WEIGHTS_PATH`
- `CATALOG_DIR`, `SIMILARITY_THRESHOLD`

## Running

Via `docker compose up --build` from the repo root. For local development without Docker,
the model weights still need to be available at the same paths as the environment
variables above.

## Deliberately-kept limitations

No authentication, no routes beyond the three endpoints above, no training loop inside
this container. See `CLAUDE.md` at the repo root for the full rationale.
