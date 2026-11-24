"""Colours and Qt style sheets."""

BG = "#0f172a"
PANEL = "#1e293b"
BORDER = "#334155"
ACCENT = "#38bdf8"
SELECTED = "#f472b6"
TEXT = "#f8fafc"
TEXT_DIM = "#94a3b8"
DANGER = "#ef4444"
SUCCESS = "#10b981"
WARNING = "#facc15"

FONT_FAMILY = "Segoe UI, Inter, DejaVu Sans, sans-serif"

APP_STYLESHEET = f"""
QWidget {{ font-family: {FONT_FAMILY}; }}
QMainWindow, QWidget#root {{ background-color: {BG}; color: {TEXT}; }}
QLabel {{ color: {TEXT}; background: transparent; }}
QToolTip {{ background: {PANEL}; color: {TEXT}; border: 1px solid {BORDER}; }}

QTabWidget::pane {{ border: none; background: {BG}; }}
QTabBar::tab {{ background: {PANEL}; color: {TEXT_DIM}; padding: 10px 22px; margin-right: 2px;
               border-top-left-radius: 6px; border-top-right-radius: 6px; }}
QTabBar::tab:selected {{ background: {ACCENT}; color: black; font-weight: bold; }}

QLineEdit {{ padding: 12px; background: {BG}; border: 1px solid {BORDER}; border-radius: 8px; color: {TEXT}; }}
QLineEdit:focus {{ border: 1px solid {ACCENT}; }}

QPushButton {{ background: {BORDER}; padding: 14px; border: none; border-radius: 8px;
              font-weight: bold; color: {TEXT}; text-align: left; }}
QPushButton:hover {{ background: #475569; }}
QPushButton:disabled {{ color: #64748b; }}
QPushButton#primary {{ background: {ACCENT}; color: black; text-align: center; }}
QPushButton#primary:hover {{ background: #7dd3fc; }}
QPushButton#primary:disabled {{ background: #1e3a5f; color: {TEXT_DIM}; }}

QFrame#panel {{ background-color: {PANEL}; border-radius: 15px; }}
QScrollArea {{ background: transparent; border: none; }}

QSlider::groove:horizontal {{ height: 8px; background: {BORDER}; border-radius: 4px; }}
QSlider::handle:horizontal {{ background: {ACCENT}; width: 16px; margin: -4px 0; border-radius: 8px; }}

QTableWidget {{ background-color: {PANEL}; border: none; gridline-color: {BORDER}; color: {TEXT}; }}
QHeaderView::section {{ background-color: {BG}; color: {ACCENT}; padding: 6px; border: none; font-weight: bold; }}

QFileDialog, QMessageBox, QDialog {{ background-color: {PANEL}; color: {TEXT}; }}
QFileDialog QWidget, QMessageBox QWidget {{ color: {TEXT}; }}
QFileDialog QPushButton, QMessageBox QPushButton {{ text-align: center; padding: 8px 16px; }}
QListView, QTreeView, QComboBox {{ background: {BG}; color: {TEXT}; border: 1px solid {BORDER}; }}
"""
