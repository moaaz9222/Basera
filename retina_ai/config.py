"""Central configuration: paths and constants.

Every path can be overridden with an environment variable, which is how the
Docker image points the app at its mounted ``/app/data`` volume.
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _path(env: str, default: Path) -> Path:
    return Path(os.environ.get(env, default)).expanduser().resolve()


MODELS_DIR = _path("RETINA_MODELS_DIR", PROJECT_ROOT / "models")
DATA_DIR = _path("RETINA_DATA_DIR", PROJECT_ROOT / "data")
IMAGES_DIR = _path("RETINA_IMAGES_DIR", DATA_DIR / "images")
REPORTS_DIR = _path("RETINA_REPORTS_DIR", DATA_DIR / "reports")
DATABASE_FILE = _path("RETINA_DATABASE_FILE", DATA_DIR / "patient_records.csv")
SAMPLES_DIR = _path("RETINA_SAMPLES_DIR", PROJECT_ROOT / "samples")

# Run full-screen without window decorations (used inside Docker / noVNC).
KIOSK_MODE = os.environ.get("RETINA_KIOSK", "0") == "1"

MODEL_FILES = {
    "base": "best_retina_model.keras",              # EfficientNet-B0, 46 labels
    "densenet": "best_densenet_oversampled.keras",  # DenseNet-121, 46 labels (oversampled)
    "sniper": "best_sniper_model.keras",            # DenseNet-121, 9 rare labels
    "scavenger": "best_scavenger_model.keras",      # DenseNet-121, 46 labels, CLAHE input
}

IMAGE_SIZE = (224, 224)
RISK_THRESHOLD = 0.5
APP_NAME = "Retina AI"
APP_VERSION = "1.0.0"


def ensure_dirs() -> None:
    for d in (DATA_DIR, IMAGES_DIR, REPORTS_DIR):
        d.mkdir(parents=True, exist_ok=True)
