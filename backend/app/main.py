"""WarungVision backend. FastAPI, synchronous core-inference only.

Single primary endpoint: POST /recognize
  Input: an uploaded photo
  Flow: detect boxes -> crop -> embed -> nearest-neighbor vs local catalog
  Output: table of recognized products (JSON)

Also: POST /onboard to register a new product into the local catalog
(one photo -> one embedding -> stored). This IS core to the product
(not a "background pipeline"), so it stays in-scope for MVP.
"""
from __future__ import annotations

import io
import os
import tempfile

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from PIL import Image

from app.catalog import get_gallery
from app.detector import InvalidImageError, get_detector
from app.embedder import get_embedder
from app.schemas import DetectedProduct, OnboardResponse, RecognizeResponse

app = FastAPI(title="WarungVision API", version="0.1.0")


@app.on_event("startup")
def load_models() -> None:
    # Force singletons to initialize at startup, not on first request,
    # so the first user-facing call isn't slowed by cold-start model loading.
    get_detector()
    get_embedder()
    get_gallery()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/recognize", response_model=RecognizeResponse)
async def recognize(file: UploadFile = File(...)) -> RecognizeResponse:
    detector = get_detector()
    embedder = get_embedder()
    gallery = get_gallery()

    raw = await file.read()

    # detector expects a path; persist the upload to a per-request temp file
    fd, tmp_path = tempfile.mkstemp(suffix=".jpg")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)

        try:
            detections = detector.detect_products(tmp_path)
        except InvalidImageError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        os.remove(tmp_path)

    items: list[DetectedProduct] = []
    unknown_count = 0

    for det in detections:
        vector = embedder.embed(det.crop)
        name, similarity = gallery.search(vector)

        if name is None:
            unknown_count += 1
            items.append(
                DetectedProduct(
                    product_name="Belum dikenal",
                    confidence=round(similarity, 3),
                    bbox=det.bbox,
                    is_known=False,
                )
            )
        else:
            items.append(
                DetectedProduct(
                    product_name=name,
                    confidence=round(similarity, 3),
                    bbox=det.bbox,
                    is_known=True,
                )
            )

    return RecognizeResponse(items=items, unknown_count=unknown_count)


@app.post("/onboard", response_model=OnboardResponse)
async def onboard(
    product_name: str = Form(...),
    file: UploadFile = File(...),
) -> OnboardResponse:
    embedder = get_embedder()
    gallery = get_gallery()

    raw = await file.read()
    image = Image.open(io.BytesIO(raw)).convert("RGB")

    vector = embedder.embed(image)
    gallery.add(product_name, vector)

    return OnboardResponse(product_name=product_name, status="registered")
