"""Wrapper around the fine-tuned, class-agnostic product-box detector.

Model: Ultralytics YOLOv8, fine-tuned on SKU-110K annotations (Goldman et al.,
"Precise Detection in Densely Packed Scenes", arXiv:1904.00853) as a single-class
("product") detector for crowded warung shelf/stack photos. `ultralytics.YOLO`
loads v8 and v11 checkpoints through the same API, so this module works
regardless of which architecture the Kaggle notebook actually exports, so keep
docs/METODOLOGI.md and the exported checkpoint in sync with whichever is used.

Loaded once at startup via get_detector(); weights are static during runtime
(MVP constraint, see CLAUDE.md).
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from PIL import Image, UnidentifiedImageError
from ultralytics import YOLO

DETECTOR_WEIGHTS_PATH = os.environ.get("DETECTOR_WEIGHTS_PATH", "/models/detector.pt")
DETECTOR_CONF_THRESHOLD = float(os.environ.get("DETECTOR_CONF_THRESHOLD", "0.35"))


class DetectorLoadError(RuntimeError):
    """Raised when the detector weights file is missing or fails to load."""


class InvalidImageError(ValueError):
    """Raised when the input image path is missing or not a readable image."""


@dataclass
class Detection:
    """One detected product candidate, ready for the embedding stage."""

    bbox: list[float]  # [xmin, ymin, xmax, ymax] in pixel coordinates
    confidence: float
    crop: Image.Image  # cropped product region, RGB, feed directly to the embedder


class ProductDetector:
    """Class-agnostic product-box detector (YOLOv8, fine-tuned on SKU-110K)."""

    def __init__(self, weights_path: str = DETECTOR_WEIGHTS_PATH) -> None:
        if not os.path.isfile(weights_path):
            raise DetectorLoadError(
                f"Detector weights not found at '{weights_path}'. Download the "
                "Kaggle-trained checkpoint and place it there (see README.md)."
            )
        try:
            self.model = YOLO(weights_path)
        except Exception as exc:  # ultralytics raises plain Exception on a bad checkpoint
            raise DetectorLoadError(
                f"Failed to load detector weights from '{weights_path}': {exc}"
            ) from exc

    def detect_products(self, image_path: str) -> list[Detection]:
        """Run detection on an image and return each candidate box with its
        confidence score and a ready-to-embed crop.

        Raises:
            InvalidImageError: image_path doesn't exist or isn't a readable image.
        """
        image = self._load_image(image_path)

        results = self.model.predict(
            source=image,
            conf=DETECTOR_CONF_THRESHOLD,
            verbose=False,
        )

        detections: list[Detection] = []
        for result in results:
            if result.boxes is None:
                continue
            boxes = result.boxes.xyxy.tolist()
            scores = result.boxes.conf.tolist()
            for box, score in zip(boxes, scores):
                x1, y1, x2, y2 = box
                crop = image.crop((int(x1), int(y1), int(x2), int(y2)))
                detections.append(
                    Detection(
                        bbox=[round(v, 2) for v in box],
                        confidence=round(float(score), 4),
                        crop=crop,
                    )
                )
        return detections

    @staticmethod
    def _load_image(image_path: str) -> Image.Image:
        if not os.path.isfile(image_path):
            raise InvalidImageError(f"Image not found at '{image_path}'.")
        try:
            return Image.open(image_path).convert("RGB")
        except UnidentifiedImageError as exc:
            raise InvalidImageError(
                f"File at '{image_path}' is not a valid image."
            ) from exc


_detector_instance: ProductDetector | None = None


def get_detector() -> ProductDetector:
    """Singleton accessor so weights load once, not per-request."""
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = ProductDetector()
    return _detector_instance
