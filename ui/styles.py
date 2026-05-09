"""
ui/styles.py
Centralised QSS stylesheet — single source of truth for all colours/fonts.
"""

# ── Colour palette ──────────────────────────────────────────────────────────
BG_PRIMARY    = "#0D0D0D"
BG_SURFACE    = "#141414"
BG_ELEVATED   = "#1A1A1A"
BG_PANEL      = "#111111"

BORDER        = "#2A2A2A"
BORDER_FOCUS  = "#444444"

TEXT_PRIMARY  = "#F0F0F0"
TEXT_SECONDARY= "#888888"
TEXT_MUTED    = "#444444"

ACCENT        = "#E8E8E8"
ACCENT_DIM    = "#555555"

SUCCESS       = "#4ADE80"
ERROR         = "#F87171"
WARNING       = "#FBBF24"

SCROLLBAR_BG  = "#1A1A1A"
SCROLLBAR_FG  = "#333333"


STYLESHEET = f"""
/* ── Global ── */
QWidget {{
    background-color: {BG_PRIMARY};
    color: {TEXT_PRIMARY};
    font-family: "Segoe UI", "SF Pro Display", sans-serif;
    font-size: 13px;
    selection-background-color: {ACCENT_DIM};
    selection-color: {TEXT_PRIMARY};
}}

QMainWindow {{
    background-color: {BG_PRIMARY};
}}

/* ── Labels ── */
QLabel {{
    background: transparent;
    color: {TEXT_PRIMARY};
}}
QLabel[class="muted"] {{
    color: {TEXT_SECONDARY};
    font-size: 11px;
}}
QLabel[class="heading"] {{
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 2px;
    color: {TEXT_SECONDARY};
    text-transform: uppercase;
}}
QLabel[class="title"] {{
    font-size: 20px;
    font-weight: 300;
    letter-spacing: 4px;
    color: {TEXT_PRIMARY};
}}

/* ── Buttons ── */
QPushButton {{
    background-color: {BG_ELEVATED};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 9px 20px;
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 0.5px;
    min-height: 36px;
}}
QPushButton:hover {{
    background-color: #222222;
    border-color: {BORDER_FOCUS};
}}
QPushButton:pressed {{
    background-color: #2A2A2A;
}}
QPushButton:disabled {{
    color: {TEXT_MUTED};
    border-color: #222222;
    background-color: {BG_SURFACE};
}}

QPushButton[class="primary"] {{
    background-color: {ACCENT};
    color: {BG_PRIMARY};
    border-color: {ACCENT};
    font-weight: 600;
}}
QPushButton[class="primary"]:hover {{
    background-color: #D0D0D0;
    border-color: #D0D0D0;
}}
QPushButton[class="primary"]:pressed {{
    background-color: #B8B8B8;
}}
QPushButton[class="primary"]:disabled {{
    background-color: {ACCENT_DIM};
    border-color: {ACCENT_DIM};
    color: {BG_PRIMARY};
}}

QPushButton[class="ghost"] {{
    background-color: transparent;
    border-color: transparent;
    color: {TEXT_SECONDARY};
}}
QPushButton[class="ghost"]:hover {{
    background-color: {BG_ELEVATED};
    color: {TEXT_PRIMARY};
    border-color: {BORDER};
}}

/* ── Scroll bars ── */
QScrollBar:vertical {{
    background: {SCROLLBAR_BG};
    width: 6px;
    border: none;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {SCROLLBAR_FG};
    border-radius: 3px;
    min-height: 30px;
}}
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar:horizontal {{
    background: {SCROLLBAR_BG};
    height: 6px;
    border: none;
    margin: 0;
}}
QScrollBar::handle:horizontal {{
    background: {SCROLLBAR_FG};
    border-radius: 3px;
    min-width: 30px;
}}
QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {{
    width: 0;
}}

/* ── Separator ── */
QFrame[frameShape="4"],
QFrame[frameShape="5"] {{
    color: {BORDER};
    border: none;
    background: {BORDER};
    max-height: 1px;
}}

/* ── Status bar ── */
QStatusBar {{
    background: {BG_SURFACE};
    color: {TEXT_SECONDARY};
    font-size: 11px;
    border-top: 1px solid {BORDER};
    padding: 0 12px;
}}
QStatusBar::item {{
    border: none;
}}

/* ── Tooltip ── */
QToolTip {{
    background-color: {BG_ELEVATED};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_FOCUS};
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 11px;
}}

/* ── Progress bar ── */
QProgressBar {{
    background: {BG_ELEVATED};
    border: none;
    border-radius: 2px;
    height: 2px;
    text-align: center;
    color: transparent;
}}
QProgressBar::chunk {{
    background: {ACCENT};
    border-radius: 2px;
}}
"""

# Colour aliases for use in Python code
COLORS = {
    "bg_primary": BG_PRIMARY,
    "bg_surface": BG_SURFACE,
    "bg_elevated": BG_ELEVATED,
    "border": BORDER,
    "border_focus": BORDER_FOCUS,
    "text_primary": TEXT_PRIMARY,
    "text_secondary": TEXT_SECONDARY,
    "text_muted": TEXT_MUTED,
    "accent": ACCENT,
    "success": SUCCESS,
    "error": ERROR,
    "warning": WARNING,
}
