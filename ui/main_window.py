"""
ui/main_window.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
from PySide6.QtCore import Qt, QThread, Signal, QObject, QTimer
from PySide6.QtGui import QCloseEvent, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFrame, QFileDialog,
    QSizePolicy, QStatusBar, QStackedWidget, QProgressBar, QMessageBox,
)

from core.image_processor import ImageProcessor, ProcessingResult
from ui.drop_zone import DropZone
from ui.preview_panel import PreviewPanel
from ui.styles import COLORS, STYLESHEET


class _InversionWorker(QObject):
    finished = Signal(object)

    def __init__(self, image: np.ndarray) -> None:
        super().__init__()
        self._image = image

    def run(self) -> None:
        result = ImageProcessor.invert(self._image)
        self.finished.emit(result)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self._original_image: Optional[np.ndarray] = None
        self._inverted_image: Optional[np.ndarray] = None
        self._source_path: Optional[Path] = None
        self._thread: Optional[QThread] = None
        self._worker: Optional[_InversionWorker] = None

        self._setup_window()
        self._build_ui()
        self._connect_signals()
        self._update_action_state()

    def _setup_window(self) -> None:
        self.setWindowTitle("Inverter")
        self.setMinimumSize(860, 560)
        self.resize(1100, 660)
        self.setStyleSheet(STYLESHEET)

        from PySide6.QtGui import QGuiApplication
        screen = QGuiApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.move(
                geo.center().x() - self.width() // 2,
                geo.center().y() - self.height() // 2,
            )

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())
        root.addWidget(self._sep())

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self._build_sidebar())
        body.addWidget(self._sep(vertical=True))
        body.addWidget(self._build_main_area(), stretch=1)
        root.addLayout(body, stretch=1)

        self._build_statusbar()

    def _build_header(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(52)
        bar.setStyleSheet(f"background: {COLORS['bg_surface']};")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 0, 20, 0)

        title = QLabel("INVERTER")
        title.setStyleSheet(
            "font-size: 13px; font-weight: 700; letter-spacing: 6px; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        sub = QLabel("· color spectrum inversion")
        sub.setStyleSheet(
            f"font-size: 11px; color: {COLORS['text_muted']}; background: transparent;"
        )
        layout.addWidget(title)
        layout.addWidget(sub)
        layout.addStretch()

        hint = QLabel("Ctrl+O  open   ·   Ctrl+R  invert   ·   Ctrl+S  save")
        hint.setStyleSheet(
            f"font-size: 10px; color: {COLORS['text_muted']}; "
            f"background: transparent; font-family: Consolas, monospace;"
        )
        layout.addWidget(hint)
        return bar

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setFixedWidth(230)
        sidebar.setStyleSheet(f"background: {COLORS['bg_surface']};")

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(14, 16, 14, 14)
        layout.setSpacing(0)

        layout.addWidget(self._section("INPUT"))
        layout.addSpacing(8)

        self._drop_zone = DropZone()
        layout.addWidget(self._drop_zone)
        layout.addSpacing(16)

        layout.addWidget(self._sep())
        layout.addSpacing(16)

        layout.addWidget(self._section("FILE INFO"))
        layout.addSpacing(10)
        self._build_meta(layout)

        layout.addStretch()
        layout.addWidget(self._sep())
        layout.addSpacing(12)

        # ── Buttons ──
        self._invert_btn = QPushButton("Invert Colors")
        self._invert_btn.setProperty("class", "primary")
        self._invert_btn.setFixedHeight(40)
        self._invert_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self._invert_btn)
        layout.addSpacing(8)

        self._save_btn = QPushButton("Save Result")
        self._save_btn.setFixedHeight(36)
        self._save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self._save_btn)
        layout.addSpacing(8)

        self._reset_btn = QPushButton("Reset")
        self._reset_btn.setProperty("class", "ghost")
        self._reset_btn.setFixedHeight(32)
        self._reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self._reset_btn)

        return sidebar

    def _build_meta(self, layout: QVBoxLayout) -> None:
        self._meta_labels: dict[str, QLabel] = {}

        def row(key: str, attr: str) -> None:
            w = QWidget()
            w.setStyleSheet("background: transparent;")
            hl = QHBoxLayout(w)
            hl.setContentsMargins(0, 0, 0, 2)
            k = QLabel(key)
            k.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 10px; background: transparent;")
            v = QLabel("—")
            v.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px; background: transparent;")
            v.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            hl.addWidget(k)
            hl.addStretch()
            hl.addWidget(v)
            layout.addWidget(w)
            self._meta_labels[attr] = v

        row("filename", "filename")
        row("dimensions", "size")
        row("format", "format")
        row("file size", "filesize")

    def _build_main_area(self) -> QWidget:
        area = QWidget()
        area.setStyleSheet(f"background: {COLORS['bg_primary']};")
        layout = QVBoxLayout(area)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self._stack = QStackedWidget()

        # Page 0 — empty
        empty_page = QWidget()
        el = QVBoxLayout(empty_page)
        el.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint = QLabel("Load an image from the sidebar\nto see the before / after preview")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 13px; background: transparent;"
        )
        el.addWidget(hint)

        # Page 1 — preview
        self._preview = PreviewPanel()

        self._stack.addWidget(empty_page)
        self._stack.addWidget(self._preview)
        layout.addWidget(self._stack)

        self._progress = QProgressBar()
        self._progress.setRange(0, 0)
        self._progress.setFixedHeight(2)
        self._progress.setVisible(False)
        layout.addWidget(self._progress)

        return area

    def _build_statusbar(self) -> None:
        sb = QStatusBar()
        sb.setFixedHeight(26)
        self.setStatusBar(sb)
        self._status_label = QLabel("Ready — drag an image or use Browse")
        self._status_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px;")
        sb.addWidget(self._status_label)

    # ── Helpers ──────────────────────────────────────────────────────

    @staticmethod
    def _sep(vertical: bool = False) -> QFrame:
        f = QFrame()
        f.setFrameShape(QFrame.Shape.VLine if vertical else QFrame.Shape.HLine)
        if vertical:
            f.setFixedWidth(1)
        else:
            f.setFixedHeight(1)
        f.setStyleSheet(f"background: #2A2A2A; border: none;")
        return f

    @staticmethod
    def _section(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet(
            "font-size: 9px; font-weight: 700; letter-spacing: 3px; "
            "color: #444444; background: transparent;"
        )
        return lbl

    # ── Signal wiring ────────────────────────────────────────────────

    def _connect_signals(self) -> None:
        self._drop_zone.file_dropped.connect(self._on_file_loaded)
        self._invert_btn.clicked.connect(self._on_invert)
        self._save_btn.clicked.connect(self._on_save)
        self._reset_btn.clicked.connect(self._on_reset)

        QShortcut(QKeySequence("Ctrl+O"), self).activated.connect(
            self._drop_zone._open_dialog
        )
        QShortcut(QKeySequence("Ctrl+S"), self).activated.connect(self._on_save)
        QShortcut(QKeySequence("Ctrl+R"), self).activated.connect(self._on_invert)

    # ── Slots ────────────────────────────────────────────────────────

    def _on_file_loaded(self, path: str) -> None:
        self._set_status("Loading…")
        try:
            result = ImageProcessor.load(path)
        except Exception as e:
            self._set_status(f"Load error: {e}", error=True)
            return

        if not result.success:
            self._set_status(f"Error: {result.error}", error=True)
            QMessageBox.warning(self, "Load Error", result.error)
            return

        self._original_image = result.image
        self._inverted_image = None
        self._source_path = Path(path)

        m = result.metadata
        self._meta_labels["filename"].setText(Path(path).name)
        self._meta_labels["size"].setText(f"{m.get('width','?')} × {m.get('height','?')}")
        self._meta_labels["format"].setText(m.get("format", "—"))
        self._meta_labels["filesize"].setText(
            ImageProcessor.format_filesize(m.get("filesize", 0))
        )

        self._preview.set_original(result.image)
        self._preview.clear_inverted()
        self._stack.setCurrentIndex(1)
        self._update_action_state()
        self._set_status(f"Loaded: {Path(path).name}  ·  press Invert Colors to process")

    def _on_invert(self) -> None:
        if self._original_image is None:
            return
        self._set_busy(True)
        self._set_status("Inverting…")

        self._thread = QThread()
        self._worker = _InversionWorker(self._original_image)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.finished.connect(self._on_inversion_done)
        self._worker.finished.connect(self._thread.quit)
        self._thread.finished.connect(self._thread.deleteLater)
        self._thread.start()

    def _on_inversion_done(self, result: ProcessingResult) -> None:
        self._set_busy(False)
        if not result.success:
            self._set_status(f"Inversion failed: {result.error}", error=True)
            return
        self._inverted_image = result.image
        self._preview.set_inverted(result.image)
        self._update_action_state()
        self._set_status("Done ✓  ·  press Save Result to export")

    def _on_save(self) -> None:
        if self._inverted_image is None:
            return
        default = str(
            ImageProcessor.suggest_output_path(self._source_path)
            if self._source_path else Path.home() / "inverted.png"
        )
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Inverted Image", default,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;WEBP (*.webp);;BMP (*.bmp)",
        )
        if not path:
            return
        result = ImageProcessor.save(self._inverted_image, path)
        if result.success:
            size = ImageProcessor.format_filesize(result.metadata.get("filesize", 0))
            self._set_status(f"Saved: {Path(path).name}  ({size}) ✓")
        else:
            self._set_status(f"Save failed: {result.error}", error=True)

    def _on_reset(self) -> None:
        self._original_image = None
        self._inverted_image = None
        self._source_path = None
        self._preview.clear()
        self._stack.setCurrentIndex(0)
        for lbl in self._meta_labels.values():
            lbl.setText("—")
        self._update_action_state()
        self._set_status("Ready — drag an image or use Browse")

    # ── State helpers ─────────────────────────────────────────────────

    def _update_action_state(self) -> None:
        has_img = self._original_image is not None
        has_inv = self._inverted_image is not None
        self._invert_btn.setEnabled(has_img)
        self._save_btn.setEnabled(has_inv)
        self._reset_btn.setEnabled(has_img)

    def _set_busy(self, busy: bool) -> None:
        self._progress.setVisible(busy)
        self._invert_btn.setEnabled(not busy)
        self._save_btn.setEnabled(not busy and self._inverted_image is not None)

    def _set_status(self, text: str, error: bool = False) -> None:
        color = COLORS["error"] if error else COLORS["text_secondary"]
        self._status_label.setText(text)
        self._status_label.setStyleSheet(f"color: {color}; font-size: 11px;")

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._thread and self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(2000)
        event.accept()
