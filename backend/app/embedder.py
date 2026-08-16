"""Wrapper around the fine-tuned embedding encoder (CLIP/DINOv2 backbone,
metric-learning fine-tuned on RPC) used to turn a cropped product image into
a fixed-size vector for nearest-neighbor catalog matching.
"""
from __future__ import annotations

import os

import numpy as np
import torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModel

ENCODER_WEIGHTS_PATH = os.environ.get("ENCODER_WEIGHTS_PATH", "/models/encoder")
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


class ProductEmbedder:
    def __init__(self, weights_path: str = ENCODER_WEIGHTS_PATH):
        # weights_path points to a local dir with the fine-tuned checkpoint
        # exported from the Kaggle training notebook (config + weights).
        self.processor = AutoImageProcessor.from_pretrained(weights_path)
        self.model = AutoModel.from_pretrained(weights_path).to(DEVICE).eval()

    @torch.no_grad()
    def embed(self, crop: Image.Image) -> np.ndarray:
        inputs = self.processor(images=crop, return_tensors="pt").to(DEVICE)
        outputs = self.model(**inputs)
        vec = outputs.pooler_output.squeeze(0).cpu().numpy()
        vec = vec / (np.linalg.norm(vec) + 1e-8)  # L2-normalize for cosine sim
        return vec


_embedder_instance: ProductEmbedder | None = None


def get_embedder() -> ProductEmbedder:
    global _embedder_instance
    if _embedder_instance is None:
        _embedder_instance = ProductEmbedder()
    return _embedder_instance
