"""
ui/preview_panel.py
"""

from __future__ import annotations
from typing import Optional

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap, QPainter, QColor, QPen, QFont
from PySide6.QtWidgets import QWidget, QHBoxLayout, QSizePolicy


class ImageView(QWidget):
    def __init__(self, label_text: str, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._pixmap: Optional[QPixmap] = None
        self._label_text = label_text
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(200, 200)

    def set_image(self, image: np.ndarray) -> None:
        h, w, ch = image.shape
        qimage = QImage(image.tobytes(), w, h, w * ch, QImage.Format.Format_RGBA8888)
        self._pixmap = QPixmap.fromImage(qimage)
        self.update()

    def clear(self) -> None:
        self._pixmap = None
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        w, h = self.width(), self.height()

        # Border
        painter.setPen(QPen(QColor(42, 42, 42), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(0, 0, w - 1, h - 1)

        if self._pixmap is None:
            painter.setPen(QColor(68, 68, 68))
            painter.setFont(QFont("Segoe UI", 10))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "—")
            painter.end()
            return

        # Checkerboard for transparency
        cell = 12
        for row in range(h // cell + 1):
            for col in range(w // cell + 1):
                color = QColor(28, 28, 28) if (row + col) % 2 == 0 else QColor(22, 22, 22)
                painter.fillRect(col * cell, row * cell, cell, cell, color)

        # Scaled image
        scaled = self._pixmap.scaled(
            w - 2, h - 2,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        x = (w - scaled.width()) // 2
        y = (h - scaled.height()) // 2
        painter.drawPixmap(x, y, scaled)

        # Badge
        painter.save()
        font = QFont("Segoe UI", 8)
        painter.setFont(font)
        fm = painter.fontMetrics()
        tw = fm.horizontalAdvance(self._label_text)
        th = fm.height()
        from PySide6.QtCore import QRect
        badge = QRect(8, 8, tw + 16, th + 8)
        painter.fillRect(badge, QColor(0, 0, 0, 160))
        painter.setPen(QColor(160, 160, 160))
        painter.drawText(badge, Qt.AlignmentFlag.AlignCenter, self._label_text)
        painter.restore()
        painter.end()


class PreviewPanel(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        self._original_view = ImageView("ORIGINAL")
        self._inverted_view = ImageView("INVERTED")
        layout.addWidget(self._original_view)
        layout.addWidget(self._inverted_view)

    def set_original(self, image: np.ndarray) -> None:
        self._original_view.set_image(image)

    def set_inverted(self, image: np.ndarray) -> None:
        self._inverted_view.set_image(image)

    def clear(self) -> None:
        self._original_view.clear()
        self._inverted_view.clear()

    def clear_inverted(self) -> None:
        self._inverted_view.clear()
