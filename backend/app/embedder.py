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
        return self.embed_batch([crop])[0]

    @torch.no_grad()
    def embed_batch(self, crops: list[Image.Image], batch_size: int = 32) -> np.ndarray:
        """Embed many crops in chunks of batch_size (one forward pass per
        chunk) instead of one forward pass per crop. A single /recognize
        photo of a warung shelf can hold dozens of detections; embedding
        them one at a time on CPU was slow enough to blow past typical HTTP
        client timeouts (60s in the Streamlit frontend).
        """
        if not crops:
            return np.zeros((0, self.model.config.hidden_size), dtype=np.float32)

        vectors = []
        for start in range(0, len(crops), batch_size):
            chunk = crops[start:start + batch_size]
            inputs = self.processor(images=chunk, return_tensors="pt").to(DEVICE)
            outputs = self.model(**inputs)
            chunk_vecs = outputs.pooler_output.cpu().numpy()
            norms = np.linalg.norm(chunk_vecs, axis=1, keepdims=True) + 1e-8
            vectors.append(chunk_vecs / norms)  # L2-normalize for cosine sim
        return np.concatenate(vectors, axis=0).astype(np.float32)


_embedder_instance: ProductEmbedder | None = None


def get_embedder() -> ProductEmbedder:
    global _embedder_instance
    if _embedder_instance is None:
        _embedder_instance = ProductEmbedder()
    return _embedder_instance
