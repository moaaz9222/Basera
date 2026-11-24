"""Classical computer-vision visualisations shown next to the AI results.

All functions take / return OpenCV-style **BGR** ``uint8`` arrays.
"""

import cv2
import numpy as np


def read_image(path: str) -> np.ndarray | None:
    """``cv2.imread`` that also works with non-ASCII (e.g. Arabic) file paths."""
    try:
        data = np.fromfile(path, dtype=np.uint8)
        return cv2.imdecode(data, cv2.IMREAD_COLOR)
    except OSError:
        return None


def apply_clahe(img_bgr: np.ndarray, clip_limit: float = 3.0) -> np.ndarray:
    """Contrast-limited adaptive histogram equalisation on the L channel."""
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(8, 8)).apply(l)
    return cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)


def draw_hud(img: np.ndarray) -> np.ndarray:
    """Sci-fi style corner brackets + crosshair overlay."""
    overlay = img.copy()
    h, w = img.shape[:2]
    color = (255, 255, 0)
    length, t = int(min(h, w) * 0.1), 2
    for (x, y, dx, dy) in [(0, 0, 1, 1), (w, 0, -1, 1), (0, h, 1, -1), (w, h, -1, -1)]:
        cv2.line(overlay, (x, y), (x + dx * length, y), color, t)
        cv2.line(overlay, (x, y), (x, y + dy * length), color, t)

    cx, cy = w // 2, h // 2
    cv2.line(overlay, (cx - 20, cy), (cx + 20, cy), (200, 200, 200), 1)
    cv2.line(overlay, (cx, cy - 20), (cx, cy + 20), (200, 200, 200), 1)

    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(overlay, "RETINA AI | DIAGNOSTIC VIEW", (20, 30), font, 0.6, color, 1)
    return overlay


def lesion_heatmap(img: np.ndarray) -> np.ndarray:
    """Highlights bright lesion-like regions (exudates, scars, drusen)."""
    l_channel = cv2.split(cv2.cvtColor(apply_clahe(img), cv2.COLOR_BGR2LAB))[0]
    _, thresh = cv2.threshold(l_channel, 160, 255, cv2.THRESH_BINARY)
    heat = cv2.GaussianBlur(thresh, (25, 25), 15)
    return cv2.applyColorMap(heat, cv2.COLORMAP_TURBO)


def segment_vessels(img: np.ndarray) -> np.ndarray:
    """Frangi-filter vessel segmentation, returned as green vessels on black."""
    from skimage.filters import frangi  # heavy import, keep it lazy

    h, w = img.shape[:2]
    scale = 500 / max(h, w)
    small = cv2.resize(img, (int(w * scale), int(h * scale)))
    green_inv = 255 - small[:, :, 1]
    enhanced = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(green_inv)
    vesselness = frangi(enhanced, sigmas=range(1, 4), black_ridges=False)
    rng = vesselness.max() - vesselness.min()
    vesselness = (vesselness - vesselness.min()) / (rng if rng > 0 else 1)
    _, binary = cv2.threshold((vesselness * 255).astype(np.uint8), 30, 255, cv2.THRESH_BINARY)

    out = np.zeros_like(img)
    out[:, :, 1] = cv2.resize(binary, (w, h), interpolation=cv2.INTER_LINEAR)
    return out
