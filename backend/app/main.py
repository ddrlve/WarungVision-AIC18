"""WarungVision backend. FastAPI, synchronous core-inference only.

Single primary endpoint: POST /recognize
  Input: an uploaded photo
  Flow: detect boxes -> crop -> embed -> nearest-neighbor vs local catalog
  Output: table of recognized products (JSON)

Also: POST /onboard to register a new product into the local catalog
(one photo -> one embedding -> stored). This IS core to the product
(not a "background pipeline"), so it stays in-scope for MVP.

Onboarding runs the same detect -> crop step as /recognize before embedding,
so the gallery vector and a future query vector come from the same kind of
input (a tight product crop), not a full photo with background the encoder
never saw during training. If the detector finds nothing (a close-up,
single-product onboarding photo looks nothing like SKU-110K's multi-product
shelf training images, so this happens), onboarding falls back to embedding
the full photo rather than blocking registration outright.
"""
from __future__ import annotations

import io
import os
import tempfile

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from PIL import Image

from app.catalog import get_gallery
from app.detector import Detection, InvalidImageError, get_detector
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


def _detect_from_upload(raw: bytes) -> list[Detection]:
    """Persist an upload to a temp file and run detection on it.

    detect_products() needs a filesystem path, not raw bytes; shared by
    /recognize and /onboard so both go through the exact same detect step.
    """
    detector = get_detector()
    fd, tmp_path = tempfile.mkstemp(suffix=".jpg")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
        return detector.detect_products(tmp_path)
    finally:
        os.remove(tmp_path)


@app.post("/recognize", response_model=RecognizeResponse)
async def recognize(file: UploadFile = File(...)) -> RecognizeResponse:
    embedder = get_embedder()
    gallery = get_gallery()

    raw = await file.read()
    try:
        detections = _detect_from_upload(raw)
    except InvalidImageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    items: list[DetectedProduct] = []
    unknown_count = 0

    # One batched forward pass instead of one per detection, a crowded shelf
    # photo can easily produce 50-150+ boxes, embedding those one at a time
    # on CPU was slow enough to exceed the frontend's HTTP timeout.
    vectors = embedder.embed_batch([det.crop for det in detections])

    for det, vector in zip(detections, vectors):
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
    try:
        detections = _detect_from_upload(raw)
    except InvalidImageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if detections:
        # Onboarding is meant to be one product per photo; if the detector
        # finds more than one box (background clutter, a second item in
        # frame), take the most confident one instead of guessing or
        # averaging crops.
        best_detection = max(detections, key=lambda d: d.confidence)
        crop = best_detection.crop
    else:
        # The detector is trained on SKU-110K shelf photos (many small
        # products packed together), a close-up single-product onboarding
        # photo is a different enough composition that it can find nothing.
        # Fall back to the full photo rather than blocking registration,
        # a worse-but-usable embedding beats none at all.
        crop = Image.open(io.BytesIO(raw)).convert("RGB")

    vector = embedder.embed(crop)
    gallery.add(product_name, vector)

    return OnboardResponse(product_name=product_name, status="registered")
