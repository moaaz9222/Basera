"""Reusable widgets and helpers."""

import cv2
import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QCursor, QImage, QPixmap
from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout

from . import theme


def bgr_to_pixmap(img: np.ndarray | None) -> QPixmap:
    """Convert an OpenCV BGR / grayscale ``uint8`` array to a ``QPixmap``."""
    if img is None:
        return QPixmap(100, 100)
    if img.dtype != np.uint8:
        img = np.clip(img, 0, 255).astype(np.uint8)
    if img.ndim == 3:
        rgb = np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format.Format_RGB888)
    else:
        gray = np.ascontiguousarray(img)
        h, w = gray.shape
        qimg = QImage(gray.data, w, h, w, QImage.Format.Format_Grayscale8)
    return QPixmap.fromImage(qimg.copy())


class ThumbnailCard(QFrame):
    """Clickable preview card used to switch between visualisation layers."""

    clicked = pyqtSignal(str)

    def __init__(self, title: str, view_id: str):
        super().__init__()
        self.view_id = view_id
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setFixedSize(160, 140)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)

        self.lbl_img = QLabel()
        self.lbl_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_img.setStyleSheet("background: black; border-radius: 5px; border: none;")
        layout.addWidget(self.lbl_img)

        self.lbl_title = QLabel(title)
        self.lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_title.setStyleSheet("font-size: 10px; font-weight: bold; border: none;")
        layout.addWidget(self.lbl_title)
        self.set_active(False)

    def set_image(self, pixmap: QPixmap) -> None:
        self.lbl_img.setPixmap(pixmap.scaled(
            140, 100, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def set_active(self, active: bool) -> None:
        color = theme.SELECTED if active else theme.BORDER
        self.setStyleSheet(
            f"ThumbnailCard {{ background-color: {theme.PANEL}; border: 2px solid {color}; border-radius: 10px; }}"
            f"ThumbnailCard:hover {{ border: 2px solid {theme.ACCENT}; }}")

    def mousePressEvent(self, event):  # noqa: N802 (Qt naming)
        self.clicked.emit(self.view_id)
        super().mousePressEvent(event)


class ChartCanvas(FigureCanvas):
    """Small horizontal bar chart of the top findings."""

    def __init__(self, width: float = 5, height: float = 3, dpi: int = 100):
        fig = Figure(figsize=(width, height), dpi=dpi, facecolor=theme.PANEL)
        self.axes = fig.add_subplot(111)
        super().__init__(fig)
        self.clear()

    def _style(self) -> None:
        ax = self.axes
        ax.set_facecolor(theme.PANEL)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("bottom", "left"):
            ax.spines[side].set_color(theme.TEXT_DIM)
        ax.tick_params(colors=theme.TEXT_DIM, labelsize=8)

    def clear(self) -> None:
        self.axes.clear()
        self._style()
        self.draw()

    def plot(self, data: list[tuple[str, float]]) -> None:
        self.axes.clear()
        self._style()
        names = [n if len(n) <= 22 else n[:21] + "…" for n, _ in data]
        scores = [s for _, s in data]
        self.axes.barh(range(len(names)), scores, color=theme.ACCENT)
        self.axes.set_yticks(range(len(names)))
        self.axes.set_yticklabels(names, color=theme.TEXT, fontsize=8)
        self.axes.set_xlim(0, 1)
        self.axes.invert_yaxis()
        self.figure.tight_layout()
        self.draw()
