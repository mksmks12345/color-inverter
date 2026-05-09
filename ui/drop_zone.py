"""
ui/drop_zone.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QDragEnterEvent, QDragLeaveEvent, QDropEvent, QPainter, QPen
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".tif"}


class DropZone(QWidget):
    file_dropped = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setMinimumSize(200, 180)
        self._is_drag_over = False
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)

        self._icon_label = QLabel("⬡")
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._icon_label.setStyleSheet("font-size: 32px; color: #555555; background: transparent;")

        self._title_label = QLabel("Drop image here")
        self._title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._title_label.setStyleSheet(
            "font-size: 13px; color: #888888; background: transparent;"
        )

        self._sub_label = QLabel("PNG · JPG · WEBP · BMP")
        self._sub_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._sub_label.setStyleSheet("font-size: 10px; color: #444444; background: transparent;")

        self._browse_btn = QPushButton("Browse file")
        self._browse_btn.setFixedWidth(110)
        self._browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._browse_btn.clicked.connect(self._open_dialog)
        self._browse_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #888888;
                border: 1px solid #333333;
                border-radius: 5px;
                padding: 6px 14px;
                font-size: 11px;
            }
            QPushButton:hover {
                color: #F0F0F0;
                border-color: #555555;
                background: #1A1A1A;
            }
        """)

        layout.addWidget(self._icon_label)
        layout.addWidget(self._title_label)
        layout.addWidget(self._sub_label)
        layout.addSpacing(6)
        layout.addWidget(self._browse_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._is_drag_over = True
            self.update()
        else:
            event.ignore()

    def dragLeaveEvent(self, event: QDragLeaveEvent) -> None:
        self._is_drag_over = False
        self.update()

    def dropEvent(self, event: QDropEvent) -> None:
        self._is_drag_over = False
        self.update()
        urls = event.mimeData().urls()
        if not urls:
            return
        path = urls[0].toLocalFile()
        if Path(path).suffix.lower() in SUPPORTED_EXTENSIONS:
            self.file_dropped.emit(path)
        event.acceptProposedAction()

    def _open_dialog(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Image",
            "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp *.tiff *.tif)",
        )
        if path:
            self.file_dropped.emit(path)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect().adjusted(2, 2, -2, -2)
        if self._is_drag_over:
            painter.fillRect(rect, QColor(255, 255, 255, 10))
        pen = QPen()
        pen.setWidth(1)
        pen.setStyle(Qt.PenStyle.DashLine)
        pen.setDashPattern([6, 4])
        pen.setColor(QColor(200, 200, 200, 160) if self._is_drag_over else QColor(70, 70, 70, 140))
        painter.setPen(pen)
        painter.drawRoundedRect(rect, 8, 8)
        painter.end()
