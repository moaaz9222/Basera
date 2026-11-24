"""Inference engine: loads the 4 Keras models and fuses their predictions."""

import os

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")  # hide TensorFlow info spam

import cv2
import numpy as np

from . import config
from .labels import ALL_CODES, FULL_NAMES, SCAVENGER_TARGETS, SNIPER_TARGETS
from .vision import apply_clahe, read_image

N_LABELS = len(ALL_CODES)


class RetinaSystem:
    """Quad-model ensemble for multi-label retinal disease screening.

    * ``base``      - EfficientNet-B0 generalist (used for the overall *Disease Risk*)
    * ``densenet``  - DenseNet-121 generalist trained on an oversampled set (the backbone of the result)
    * ``sniper``    - DenseNet-121 specialist for 9 rare / subtle findings
    * ``scavenger`` - DenseNet-121 trained on CLAHE-enhanced images, used for subtle findings
    """

    def __init__(self, models_dir=config.MODELS_DIR, verbose: bool = True):
        self.models_dir = models_dir
        self.verbose = verbose
        self.models: dict = {}
        self.load_models()

    def _log(self, msg: str) -> None:
        if self.verbose:
            print(msg, flush=True)

    # ------------------------------------------------------------------ loading
    def load_models(self) -> None:
        import tensorflow as tf  # imported lazily so the UI can open instantly

        self._log("[retina-ai] Loading AI models ...")
        for key, filename in config.MODEL_FILES.items():
            path = os.path.join(self.models_dir, filename)
            if os.path.exists(path):
                self._log(f"   - {filename}")
                self.models[key] = tf.keras.models.load_model(path, compile=False)
            else:
                self._log(f"   ! MISSING: {path}")
                self.models[key] = None
        self._log(f"[retina-ai] {self.loaded_count}/{len(config.MODEL_FILES)} models ready.")

    @property
    def loaded_count(self) -> int:
        return sum(m is not None for m in self.models.values())

    # ---------------------------------------------------------------- inference
    @staticmethod
    def _prepare(img_bgr: np.ndarray) -> np.ndarray:
        rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        x = cv2.resize(rgb, config.IMAGE_SIZE).astype("float32") / 255.0
        return np.expand_dims(x, axis=0)

    def _predict(self, key: str, x: np.ndarray, size: int) -> np.ndarray:
        model = self.models.get(key)
        if model is None:
            return np.zeros(size, dtype="float32")
        return model.predict(x, verbose=0)[0]

    @staticmethod
    def _fuse_specialist(scores: np.ndarray, preds: np.ndarray, targets: list[str]) -> None:
        """Max-fuse a specialist's opinion into ``scores`` for its target labels.

        A specialist either outputs only its own targets (``len(preds) == len(targets)``)
        or the full 46-label vector, in which case we read each target at its own index.
        """
        full_vector = len(preds) == N_LABELS
        for i, code in enumerate(targets):
            idx = ALL_CODES.index(code)
            value = preds[idx] if full_vector else preds[i]
            scores[idx] = max(scores[idx], value)

    def analyze_array(self, img_bgr: np.ndarray) -> list[tuple[str, float]]:
        x_std = self._prepare(img_bgr)
        x_clahe = self._prepare(apply_clahe(img_bgr))

        p_base = self._predict("base", x_std, N_LABELS)
        p_dense = self._predict("densenet", x_std, N_LABELS)
        p_sniper = self._predict("sniper", x_std, len(SNIPER_TARGETS))
        p_scav = self._predict("scavenger", x_clahe, N_LABELS)

        scores = p_dense.astype("float32").copy()          # DenseNet is the base opinion
        risk = ALL_CODES.index("Disease_Risk")
        scores[risk] = max(scores[risk], p_base[risk])      # generalist risk score
        self._fuse_specialist(scores, p_sniper, SNIPER_TARGETS)
        self._fuse_specialist(scores, p_scav, SCAVENGER_TARGETS)

        results = [(FULL_NAMES.get(code, code), float(s)) for code, s in zip(ALL_CODES, scores)]
        results.sort(key=lambda r: r[1], reverse=True)
        return results

    def analyze_image(self, img_path: str) -> list[tuple[str, float]]:
        """Return ``[(disease name, confidence 0..1), ...]`` sorted by confidence."""
        img = read_image(img_path)
        if img is None:
            self._log(f"[retina-ai] Could not read image: {img_path}")
            return []
        return self.analyze_array(img)
