"""
core/image_processor.py
Pure image-processing logic — no UI dependencies.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
from PIL import Image


SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}


@dataclass
class ProcessingResult:
    """Immutable result returned by ImageProcessor methods."""

    success: bool
    image: Optional[np.ndarray] = None
    error: str = ""
    metadata: dict = field(default_factory=dict)


class ImageProcessor:
    """
    Stateless image-processing utility.

    All methods are static / class-level so that the UI layer
    never needs to instantiate more than one object.
    """

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    @staticmethod
    def load(path: str | Path) -> ProcessingResult:
        """Load an image from *path* and return it as an RGBA numpy array."""
        path = Path(path)

        if not path.exists():
            return ProcessingResult(success=False, error=f"File not found: {path}")

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            return ProcessingResult(
                success=False,
                error=f"Unsupported format '{path.suffix}'. "
                      f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}",
            )

        try:
            # Use Pillow for robust format support (especially WEBP)
            pil_img = Image.open(path).convert("RGBA")
            arr = np.array(pil_img, dtype=np.uint8)

            metadata = {
                "width": pil_img.width,
                "height": pil_img.height,
                "format": pil_img.format or path.suffix.lstrip(".").upper(),
                "mode": pil_img.mode,
                "path": str(path),
                "filename": path.name,
                "filesize": path.stat().st_size,
            }

            return ProcessingResult(success=True, image=arr, metadata=metadata)

        except Exception as exc:  # noqa: BLE001
            return ProcessingResult(success=False, error=f"Failed to load image: {exc}")

    # ------------------------------------------------------------------
    # Inversion
    # ------------------------------------------------------------------

    @staticmethod
    def invert(image: np.ndarray) -> ProcessingResult:
        """
        Invert RGB channels; preserve alpha channel untouched.

        The image must be an RGBA uint8 numpy array.
        """
        if image is None or image.ndim != 3 or image.shape[2] != 4:
            return ProcessingResult(
                success=False,
                error="Expected an RGBA image (H x W x 4).",
            )

        try:
            rgb = image[:, :, :3]
            alpha = image[:, :, 3:4]

            inverted_rgb = 255 - rgb
            inverted = np.concatenate([inverted_rgb, alpha], axis=2).astype(np.uint8)

            return ProcessingResult(success=True, image=inverted)

        except Exception as exc:  # noqa: BLE001
            return ProcessingResult(success=False, error=f"Inversion failed: {exc}")

    # ------------------------------------------------------------------
    # Saving
    # ------------------------------------------------------------------

    @staticmethod
    def save(image: np.ndarray, path: str | Path) -> ProcessingResult:
        """Save *image* (RGBA uint8 array) to *path*."""
        path = Path(path)

        try:
            pil_img = Image.fromarray(image, mode="RGBA")

            ext = path.suffix.lower()

            # JPEG does not support alpha — flatten over white background
            if ext in {".jpg", ".jpeg"}:
                background = Image.new("RGB", pil_img.size, (255, 255, 255))
                background.paste(pil_img, mask=pil_img.split()[3])
                background.save(path, quality=95)
            elif ext == ".webp":
                pil_img.save(path, format="WEBP", quality=95, lossless=False)
            else:
                pil_img.save(path)

            return ProcessingResult(
                success=True,
                metadata={"saved_path": str(path), "filesize": path.stat().st_size},
            )

        except Exception as exc:  # noqa: BLE001
            return ProcessingResult(success=False, error=f"Failed to save: {exc}")

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def numpy_to_qimage_data(image: np.ndarray) -> bytes:
        """Convert RGBA numpy array to raw bytes suitable for QImage."""
        return image.tobytes()

    @staticmethod
    def suggest_output_path(input_path: str | Path) -> Path:
        """Return a sensible default save path (adds '_inverted' suffix)."""
        p = Path(input_path)
        return p.with_stem(f"{p.stem}_inverted")

    @staticmethod
    def format_filesize(size_bytes: int) -> str:
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 ** 2:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / 1024 ** 2:.2f} MB"
