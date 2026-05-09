"""
main.py — application entry point.

Run:
    python main.py

Build:
    pyinstaller build.spec
"""

import sys
import os

# Allow relative imports when running from repo root
sys.path.insert(0, os.path.dirname(__file__))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from ui.main_window import MainWindow


def main() -> None:
    # High-DPI support
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Inverter")
    app.setApplicationDisplayName("Inverter")
    app.setOrganizationName("Inverter")
    app.setApplicationVersion("1.0.0")

    # App icon (if present)
    icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
