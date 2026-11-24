"""Main application window."""

from pathlib import Path

from PyQt6.QtCore import QThread, QUrl, Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap, QColor
from PyQt6.QtWidgets import (QFileDialog, QFrame, QGraphicsOpacityEffect, QGridLayout,
                             QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
                             QProgressBar, QPushButton, QScrollArea, QSlider, QTabWidget,
                             QVBoxLayout, QWidget)

from .. import config, vision
from ..database import PatientDatabase
from ..labels import RISK_LABEL
from . import theme
from .records_tab import RecordsTab
from .widgets import ChartCanvas, ThumbnailCard, bgr_to_pixmap

DESCRIPTIONS = {
    "orig": "<b>ORIGINAL SCAN</b><br>Baseline fundus photograph with a digital HUD overlay.",
    "heat": "<b>LESION HEATMAP</b><br>Highlights bright lesion-like regions. "
            "Use the slider to blend it with the original anatomy.",
    "seg": "<b>VASCULAR EXTRACTION</b><br>Frangi-filter vessel segmentation - "
           "highlights vessel thickness and tortuosity.",
}
IMAGE_FILTER = "Images (*.jpg *.jpeg *.png *.jfif *.bmp *.tif *.tiff)"


# ----------------------------------------------------------------- workers
class ModelLoader(QThread):
    loaded = pyqtSignal(object)
    failed = pyqtSignal(str)

    def run(self):
        try:
            from ..inference import RetinaSystem
            self.loaded.emit(RetinaSystem())
        except Exception as exc:  # noqa: BLE001 - surface any error in the UI
            self.failed.emit(str(exc))


class AnalysisWorker(QThread):
    finished_ok = pyqtSignal(list, object, object)
    failed = pyqtSignal(str)

    def __init__(self, system, img):
        super().__init__()
        self.system, self.img = system, img

    def run(self):
        try:
            results = self.system.analyze_array(self.img)
            heat = vision.lesion_heatmap(self.img)
            seg = vision.segment_vessels(self.img)
            self.finished_ok.emit(results, heat, seg)
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(str(exc))


# ------------------------------------------------------------------ window
class RetinaMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{config.APP_NAME} | Surgical Station Pro")

        config.ensure_dirs()
        self.db = PatientDatabase()
        self.system = None
        self.current_path: str | None = None
        self.current_img = None
        self.current_view = "orig"
        self.image_cache: dict[str, QPixmap] = {}
        self.last_results: list[tuple[str, float]] = []
        self.resize(1550, 950)

        self._build_ui()

        self.loader = ModelLoader()
        self.loader.loaded.connect(self._on_models_loaded)
        self.loader.failed.connect(lambda e: self._fatal("Could not load the AI models", e))
        self.loader.start()

    # ---------------------------------------------------------------- layout
    def _build_ui(self):
        tabs = QTabWidget()
        tabs.addTab(self._build_diagnostics_tab(), "🔬  AI DIAGNOSTICS")
        self.records_tab = RecordsTab(self.db)
        tabs.addTab(self.records_tab, "📂  PATIENT RECORDS")
        self.setCentralWidget(tabs)

    def _build_diagnostics_tab(self) -> QWidget:
        root = QWidget()
        root.setObjectName("root")
        layout = QHBoxLayout(root)
        layout.setSpacing(20)
        layout.addWidget(self._build_sidebar())
        layout.addWidget(self._build_viewer(), stretch=3)
        layout.addWidget(self._build_report_panel())
        return root

    def _build_sidebar(self) -> QFrame:
        side = QFrame(objectName="panel")
        side.setFixedWidth(280)
        lay = QVBoxLayout(side)
        lay.setContentsMargins(20, 30, 20, 30)
        lay.setSpacing(10)

        logo = QLabel("RETINA AI")
        logo.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        logo.setStyleSheet(f"color: {theme.ACCENT}; letter-spacing: 2px;")
        lay.addWidget(logo)
        sub = QLabel(f"MEDICAL STATION  v{config.APP_VERSION}")
        sub.setStyleSheet(f"color: {theme.TEXT_DIM};")
        lay.addWidget(sub)
        lay.addSpacing(30)

        self.inp_name = QLineEdit(placeholderText="Patient Name")
        self.inp_id = QLineEdit(placeholderText="Patient ID (National ID)")
        lay.addWidget(self.inp_name)
        lay.addWidget(self.inp_id)
        lay.addSpacing(10)

        self.btn_load = QPushButton("📂  LOAD IMAGE")
        self.btn_load.clicked.connect(self.load_image)
        lay.addWidget(self.btn_load)

        self.btn_analyze = QPushButton("⏳  LOADING AI MODELS…", objectName="primary")
        self.btn_analyze.setEnabled(False)
        self.btn_analyze.clicked.connect(self.start_analysis)
        lay.addWidget(self.btn_analyze)

        self.btn_export = QPushButton("📄  EXPORT REPORT")
        self.btn_export.setEnabled(False)
        self.btn_export.clicked.connect(self.export_report)
        lay.addWidget(self.btn_export)

        lay.addStretch()
        self.lbl_status = QLabel("Starting…")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setStyleSheet(f"color: {theme.TEXT_DIM}; font-size: 11px;")
        lay.addWidget(self.lbl_status)
        disclaimer = QLabel("For research & education only.\nNot a substitute for a doctor.")
        disclaimer.setStyleSheet("color: #64748b; font-size: 10px;")
        lay.addWidget(disclaimer)
        return side

    def _build_viewer(self) -> QWidget:
        center = QWidget()
        lay = QVBoxLayout(center)

        self.view_container = QWidget()
        self.view_container.setStyleSheet(
            f"background-color: black; border: 2px solid {theme.BORDER}; border-radius: 15px;")
        self.view_container.setMinimumHeight(480)
        stack = QGridLayout(self.view_container)
        stack.setContentsMargins(0, 0, 0, 0)
        self.lbl_bg = QLabel("Load a fundus image to begin", alignment=Qt.AlignmentFlag.AlignCenter)
        self.lbl_bg.setStyleSheet(f"color: {theme.TEXT_DIM}; border: none; font-size: 16px;")
        self.lbl_overlay = QLabel(alignment=Qt.AlignmentFlag.AlignCenter)
        self.lbl_overlay.setStyleSheet("border: none; background: transparent;")
        stack.addWidget(self.lbl_bg, 0, 0)
        stack.addWidget(self.lbl_overlay, 0, 0)
        lay.addWidget(self.view_container, stretch=4)

        slider_row = QHBoxLayout()
        lbl = QLabel("👁  LAYER OPACITY")
        lbl.setStyleSheet(f"color: {theme.ACCENT}; font-weight: bold;")
        slider_row.addWidget(lbl)
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(0, 100)
        self.opacity_slider.setEnabled(False)
        self.opacity_slider.valueChanged.connect(self.change_opacity)
        slider_row.addWidget(self.opacity_slider)
        lay.addLayout(slider_row)

        self.lbl_desc = QLabel("Select a view below to see details.", alignment=Qt.AlignmentFlag.AlignCenter)
        self.lbl_desc.setWordWrap(True)
        self.lbl_desc.setStyleSheet(f"color: {theme.TEXT_DIM}; font-size: 14px; padding: 10px;")
        lay.addWidget(self.lbl_desc)

        strip = QHBoxLayout()
        strip.setSpacing(15)
        strip.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.thumbs = {
            "orig": ThumbnailCard("ORIGINAL", "orig"),
            "heat": ThumbnailCard("LESION HEATMAP", "heat"),
            "seg": ThumbnailCard("VESSELS", "seg"),
        }
        for card in self.thumbs.values():
            card.clicked.connect(self.change_view)
            strip.addWidget(card)
        lay.addLayout(strip, stretch=1)
        return center

    def _build_report_panel(self) -> QFrame:
        right = QFrame(objectName="panel")
        right.setFixedWidth(360)
        lay = QVBoxLayout(right)
        title = QLabel("DIAGNOSTIC REPORT")
        title.setStyleSheet(f"color: {theme.ACCENT}; font-weight: bold; font-size: 13px; padding: 6px;")
        lay.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        self.res_layout = QVBoxLayout(content)
        self.res_layout.setContentsMargins(4, 4, 4, 4)
        self.res_layout.setSpacing(10)
        scroll.setWidget(content)
        lay.addWidget(scroll, stretch=1)

        self.canvas = ChartCanvas(width=5, height=3)
        lay.addWidget(self.canvas)
        return right

    # ----------------------------------------------------------------- slots
    def _on_models_loaded(self, system):
        self.system = system
        self.btn_analyze.setText("⚡  START DIAGNOSIS")
        self.btn_analyze.setEnabled(True)
        total = len(config.MODEL_FILES)
        msg = f"AI ready - {system.loaded_count}/{total} models loaded."
        if system.loaded_count < total:
            msg += f"\nSome model files are missing in:\n{config.MODELS_DIR}"
        self.lbl_status.setText(msg)

    def _fatal(self, title: str, detail: str):
        self.lbl_status.setText(f"{title}: {detail}")
        QMessageBox.critical(self, title, detail)

    def _file_dialog(self, save: bool, caption: str, start: Path, name_filter: str) -> str:
        dlg = QFileDialog(self, caption, str(start), name_filter)
        if save:
            dlg.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
            dlg.setDefaultSuffix("txt")
        else:
            dlg.setFileMode(QFileDialog.FileMode.ExistingFile)
        if config.KIOSK_MODE:
            # Inside Docker there is no native dialog; show handy shortcuts instead.
            dlg.setOption(QFileDialog.Option.DontUseNativeDialog, True)
            dlg.setSidebarUrls([QUrl.fromLocalFile(str(p)) for p in
                                (config.IMAGES_DIR, config.SAMPLES_DIR, config.REPORTS_DIR) if p.exists()])
            dlg.resize(900, 560)
        if dlg.exec():
            return dlg.selectedFiles()[0]
        return ""

    def load_image(self):
        start = config.IMAGES_DIR if any(config.IMAGES_DIR.glob("*.*")) else config.SAMPLES_DIR
        fname = self._file_dialog(False, "Open fundus scan", start, IMAGE_FILTER)
        if not fname:
            return
        img = vision.read_image(fname)
        if img is None:
            QMessageBox.warning(self, "Unsupported image", f"Could not read:\n{fname}")
            return

        self.current_path, self.current_img = fname, img
        self.image_cache = {"orig": bgr_to_pixmap(vision.draw_hud(img))}
        self.lbl_bg.setPixmap(self._fit(self.image_cache["orig"]))
        self.lbl_overlay.clear()

        self.thumbs["orig"].set_image(self.image_cache["orig"])
        placeholder = QPixmap(100, 100)
        placeholder.fill(QColor(theme.BORDER))
        self.thumbs["heat"].set_image(placeholder)
        self.thumbs["seg"].set_image(placeholder)

        self.change_view("orig")
        self.clear_results()
        self.btn_export.setEnabled(False)
        self.lbl_status.setText(f"Loaded: {Path(fname).name}")

    def start_analysis(self):
        if self.current_img is None:
            QMessageBox.information(self, "No image", "Please load a fundus image first.")
            return
        self.btn_analyze.setText("⏳  ANALYSING…")
        self.btn_analyze.setEnabled(False)
        self.btn_load.setEnabled(False)
        self.worker = AnalysisWorker(self.system, self.current_img)
        self.worker.finished_ok.connect(self.handle_results)
        self.worker.failed.connect(self._on_analysis_failed)
        self.worker.start()

    def _on_analysis_failed(self, err: str):
        self._reset_buttons()
        QMessageBox.critical(self, "Analysis failed", err)

    def _reset_buttons(self):
        self.btn_analyze.setText("⚡  START DIAGNOSIS")
        self.btn_analyze.setEnabled(True)
        self.btn_load.setEnabled(True)

    def handle_results(self, results, heat_np, seg_np):
        self._reset_buttons()
        self.btn_export.setEnabled(True)
        self.last_results = results

        self.image_cache["heat"] = bgr_to_pixmap(heat_np)
        self.image_cache["seg"] = bgr_to_pixmap(seg_np)
        self.thumbs["heat"].set_image(self.image_cache["heat"])
        self.thumbs["seg"].set_image(self.image_cache["seg"])
        self.opacity_slider.setValue(80)
        self.change_view("heat")

        self.clear_results()
        risk = next((s for n, s in results if n == RISK_LABEL), 0.0)
        findings = [r for r in results if r[0] != RISK_LABEL]
        sick = risk > config.RISK_THRESHOLD
        card = QLabel(f"{'PATHOLOGY DETECTED' if sick else 'NO PATHOLOGY DETECTED'}\nRisk Level: {risk:.1%}",
                      alignment=Qt.AlignmentFlag.AlignCenter)
        card.setStyleSheet(f"background: {theme.DANGER if sick else theme.SUCCESS}; color: white; "
                           "padding: 15px; border-radius: 8px; font-weight: bold; font-size: 14px;")
        self.res_layout.addWidget(card)
        self.res_layout.addSpacing(10)
        hdr = QLabel("DETAILED FINDINGS")
        hdr.setStyleSheet(f"color: {theme.TEXT_DIM}; font-weight: bold;")
        self.res_layout.addWidget(hdr)

        top5 = findings[:5]
        for name, score in top5:
            self.res_layout.addWidget(self._finding_row(name, score))
        self.res_layout.addStretch()
        self.canvas.plot(top5[:4])

        top_name = findings[0][0] if findings else "N/A"
        if self.db.add_record(self.inp_id.text().strip(), self.inp_name.text().strip(), risk, top_name):
            self.records_tab.refresh()
            self.lbl_status.setText(f"Saved to patient records ({self.db.path.name}).")

    @staticmethod
    def _finding_row(name: str, score: float) -> QWidget:
        row = QWidget()
        lay = QVBoxLayout(row)
        lay.setContentsMargins(0, 5, 0, 5)
        lay.setSpacing(3)
        h = QHBoxLayout()
        lbl_name = QLabel(name)
        lbl_name.setStyleSheet("font-size: 11px; font-weight: bold;")
        lbl_score = QLabel(f"{score:.1%}")
        lbl_score.setStyleSheet(f"color: {theme.ACCENT}; font-weight: bold;")
        h.addWidget(lbl_name)
        h.addStretch()
        h.addWidget(lbl_score)
        lay.addLayout(h)
        bar = QProgressBar(textVisible=False)
        bar.setFixedHeight(6)
        bar.setRange(0, 100)
        bar.setValue(int(score * 100))
        color = theme.DANGER if score > 0.5 else theme.WARNING if score > 0.2 else theme.ACCENT
        bar.setStyleSheet(f"QProgressBar::chunk {{ background-color: {color}; border-radius: 3px; }}"
                          f"QProgressBar {{ background-color: {theme.BORDER}; border-radius: 3px; border: none; }}")
        lay.addWidget(bar)
        return row

    def _fit(self, pix: QPixmap) -> QPixmap:
        return pix.scaled(self.view_container.size(), Qt.AspectRatioMode.KeepAspectRatio,
                          Qt.TransformationMode.SmoothTransformation)

    def change_view(self, view_id: str):
        self.lbl_desc.setText(DESCRIPTIONS.get(view_id, ""))
        if view_id == "orig" or view_id not in self.image_cache:
            self.lbl_overlay.setPixmap(QPixmap())
            self.opacity_slider.setEnabled(False)
            view_id = "orig"
        else:
            self.lbl_overlay.setPixmap(self._fit(self.image_cache[view_id]))
            self.opacity_slider.setEnabled(True)
            if self.opacity_slider.value() == 0:
                self.opacity_slider.setValue(100)
            self.change_opacity(self.opacity_slider.value())
        self.current_view = view_id
        for vid, card in self.thumbs.items():
            card.set_active(vid == view_id)

    def change_opacity(self, value: int):
        effect = QGraphicsOpacityEffect(self.lbl_overlay)
        effect.setOpacity(value / 100.0)
        self.lbl_overlay.setGraphicsEffect(effect)

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        if "orig" in self.image_cache:
            self.lbl_bg.setPixmap(self._fit(self.image_cache["orig"]))
            if self.current_view != "orig" and self.current_view in self.image_cache:
                self.lbl_overlay.setPixmap(self._fit(self.image_cache[self.current_view]))

    def clear_results(self):
        while self.res_layout.count():
            item = self.res_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.canvas.clear()

    def export_report(self):
        name = self.inp_name.text().strip() or "patient"
        safe = "".join(c for c in name if c.isalnum() or c in " _-").strip() or "patient"
        path = self._file_dialog(True, "Save report", config.REPORTS_DIR / f"{safe}_report.txt", "Text (*.txt)")
        if not path:
            return
        risk = next((s for n, s in self.last_results if n == RISK_LABEL), 0.0)
        lines = [
            f"{config.APP_NAME} - Diagnostic Report",
            "=" * 40,
            f"Patient : {self.inp_name.text().strip() or 'Unknown'}",
            f"ID      : {self.inp_id.text().strip() or 'N/A'}",
            f"Image   : {Path(self.current_path).name if self.current_path else 'N/A'}",
            f"Status  : {'PATHOLOGY DETECTED' if risk > config.RISK_THRESHOLD else 'NO PATHOLOGY DETECTED'}",
            "-" * 40,
        ]
        lines += [f"{n:<40} {s:6.1%}" for n, s in self.last_results[:10]]
        lines += ["-" * 40, "AI-assisted screening only - confirm with an ophthalmologist."]
        Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
        QMessageBox.information(self, "Report exported", f"Saved to:\n{path}")
