"""Local, file-based catalog gallery.

Deliberately simple: numpy array of embeddings + JSON metadata sidecar.
No external vector DB, no distributed storage. MVP scope forbids it.
Persisted under CATALOG_DIR so it survives container restarts via the
docker-compose volume mount.
"""
from __future__ import annotations

import json
import os

import numpy as np

CATALOG_DIR = os.environ.get("CATALOG_DIR", "/data/catalog")
SIMILARITY_THRESHOLD = float(os.environ.get("SIMILARITY_THRESHOLD", "0.75"))

_VECTORS_PATH = os.path.join(CATALOG_DIR, "vectors.npy")
_META_PATH = os.path.join(CATALOG_DIR, "meta.json")


class CatalogGallery:
    def __init__(self):
        os.makedirs(CATALOG_DIR, exist_ok=True)
        self.vectors: np.ndarray = self._load_vectors()
        self.meta: list[str] = self._load_meta()

    def _load_vectors(self) -> np.ndarray:
        if os.path.exists(_VECTORS_PATH):
            return np.load(_VECTORS_PATH)
        # Column count here never actually matters: add() replaces this
        # placeholder wholesale on the first insert (shape[0] == 0 branch),
        # and search() returns early on an empty gallery before touching it.
        # Kept at the current encoder's real output size (DINOv2-Small,
        # models/encoder/config.json: hidden_size 384) so nothing here
        # implies a stale CLIP-sized (512) embedding if someone reads it.
        return np.zeros((0, 384), dtype=np.float32)

    def _load_meta(self) -> list[str]:
        if os.path.exists(_META_PATH):
            with open(_META_PATH, "r") as f:
                return json.load(f)
        return []

    def _persist(self) -> None:
        np.save(_VECTORS_PATH, self.vectors)
        with open(_META_PATH, "w") as f:
            json.dump(self.meta, f)

    def add(self, product_name: str, vector: np.ndarray) -> None:
        """Onboard one product embedding into the gallery."""
        vector = vector.reshape(1, -1).astype(np.float32)
        self.vectors = (
            vector if self.vectors.shape[0] == 0
            else np.vstack([self.vectors, vector])
        )
        self.meta.append(product_name)
        self._persist()

    def search(self, query: np.ndarray) -> tuple[str | None, float]:
        """Return (product_name, similarity) of the closest match, or (None, 0.0)
        if the gallery is empty or nothing clears SIMILARITY_THRESHOLD."""
        if self.vectors.shape[0] == 0:
            return None, 0.0
        sims = self.vectors @ query  # vectors are L2-normalized already
        best_idx = int(np.argmax(sims))
        best_sim = float(sims[best_idx])
        if best_sim < SIMILARITY_THRESHOLD:
            return None, best_sim
        return self.meta[best_idx], best_sim


_gallery_instance: CatalogGallery | None = None


def get_gallery() -> CatalogGallery:
    global _gallery_instance
    if _gallery_instance is None:
        _gallery_instance = CatalogGallery()
    return _gallery_instance
