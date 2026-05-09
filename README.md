# Inverter — Color Spectrum Inversion Tool

A minimal, modern desktop application for inverting image colors, built with PySide6.

---

## Quick Start

```bash
# 1. Clone / download the project
cd color_inverter

# 2. Create a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate          # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python main.py
```

---

## Build `.exe` for Windows

```bash
# Option A — batch script (recommended)
build.bat

# Option B — manual
pyinstaller build.spec --clean --noconfirm
```

The output will be at `dist\Inverter.exe` (single self-contained file, ~80–120 MB).

---

## Project Structure

```
color_inverter/
├── main.py                  # Entry point
├── requirements.txt
├── build.spec               # PyInstaller spec
├── build.bat                # Windows build helper
│
├── core/
│   ├── __init__.py
│   └── image_processor.py   # All image I/O and processing — no UI deps
│
├── ui/
│   ├── __init__.py
│   ├── styles.py            # Centralised QSS stylesheet & colour palette
│   ├── drop_zone.py         # Drag-and-drop widget
│   ├── preview_panel.py     # Before / after side-by-side viewer
│   └── main_window.py       # Application shell
│
└── assets/
    └── icon.ico             # (optional) application icon
```

---

## Features

| Feature | Details |
|---|---|
| **Load images** | PNG, JPG/JPEG, WEBP, BMP, TIFF |
| **Drag & drop** | Drop any supported image onto the sidebar |
| **Browse** | File picker via the sidebar button |
| **Preview** | Side-by-side ORIGINAL / INVERTED panels |
| **Inversion** | Per-pixel RGB inversion (255 − value); alpha preserved |
| **Save** | PNG · JPG · WEBP · BMP with sane quality defaults |
| **Background processing** | Inversion runs in a QThread; UI stays responsive |
| **Dark minimal UI** | Monochrome palette, clean typography, no clutter |

---

## Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+O` | Open file dialog |
| `Ctrl+R` | Invert colors |
| `Ctrl+S` | Save result |

---

## Architecture

The project enforces a strict **UI / Core separation**:

- `core/image_processor.py` — stateless, no Qt imports. Can be used from CLI or tests.
- `ui/` — all Qt/PySide6 code. Communicates with `core` through plain Python calls and `ProcessingResult` dataclasses.
- Heavy work (inversion) is offloaded to `QThread` via a `_InversionWorker` signal/slot pair.

---

## Requirements

- Python 3.11+
- Windows 10/11 (for `.exe` build; the Python source runs on macOS/Linux too)
