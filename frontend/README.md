# frontend

Single-file Streamlit UI for WarungVision. Only two interaction flows: scan products and
register a new product into the catalog. No dashboard, no history page, no extra screens.

## Contents

```
streamlit_app.py   single UI file, two tabs
Dockerfile
requirements.txt
```

## "Pindai Produk" tab (scan products)

Upload/take a photo of a shelf or product, send it to the backend's `POST /recognize`,
display the result as a table: product name, confidence, recognized/unrecognized status.
Request timeout is 180s (not the `requests` default), a crowded shelf photo can produce
50-150+ detections, and even batched, CPU inference for all of them can take a while.

## "Daftarkan Produk Baru" tab (register a new product)

Enter a product name, upload a single product photo, send it to `POST /onboard`. The
product becomes searchable immediately, no model retraining needed.

## Configuration

`API_URL` (environment variable, see `docker-compose.yml` at the repo root) points to the
backend address. Default: `http://backend:8000` when run through Docker Compose.

## Running

Via `docker compose up --build` from the repo root, then open `http://localhost:8501`.
