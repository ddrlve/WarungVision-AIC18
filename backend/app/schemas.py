"""Pydantic request/response models for WarungVision API."""
from __future__ import annotations

from pydantic import BaseModel


class DetectedProduct(BaseModel):
    """A single recognized product from a query image."""
    product_name: str
    confidence: float
    bbox: list[float]  # [x1, y1, x2, y2] in pixel coordinates
    is_known: bool  # False if similarity fell below threshold


class RecognizeResponse(BaseModel):
    """Response payload for POST /recognize."""
    items: list[DetectedProduct]
    unknown_count: int


class OnboardRequest(BaseModel):
    """Metadata accompanying a catalog onboarding photo (sent as form field)."""
    product_name: str


class OnboardResponse(BaseModel):
    product_name: str
    status: str
