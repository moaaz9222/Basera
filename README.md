<div align="center">

![Basera Hero Banner](docs/images/hero_banner.svg)

# 👁️ Basera (Retina AI) — Ophthalmic Diagnostic Station

**Offline multi-label retinal disease screening from fundus photographs using a 4-model Deep Learning ensemble, lesion heatmaps, and Frangi vascular segmentation.**

[![CI](https://github.com/moaaz9222/Basera/actions/workflows/ci.yml/badge.svg)](https://github.com/moaaz9222/Basera/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.20-FF6F00?logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![PyQt6](https://img.shields.io/badge/UI-PyQt6-41CD52?logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![IEEE Xplore](https://img.shields.io/badge/IEEE_Xplore-Published_ITC_Egypt_2026-00629B?logo=ieee&logoColor=white)](https://ieeexplore.ieee.org/document/11765333)

<br>

![Retina AI Diagnostics View](docs/images/app_diagnostics.png)

</div>

> **Medical Disclaimer:** Retina AI is a research and educational decision-support prototype. It is **not** a certified medical device and must **not** replace examination or diagnosis by a qualified ophthalmologist.

---

## ✨ Key Features

- **46-Condition Multi-Label Screening** — Detects overall *Disease Risk* plus 45 retinal pathologies (including Diabetic Retinopathy, ARMD, Myopia, Laser Scars, Cotton Wool Spots, Optic Disc Cupping, and rare conditions) from a single fundus photograph.
- **Quad-Model AI Ensemble** — Combines an EfficientNet-B0 generalist, an oversampled DenseNet-121 backbone, and two rare-disease DenseNet-121 specialists (standard RGB + CLAHE contrast-enhanced vision).
- **Interactive Visualisation Layers** — Switch between the **Original HUD Scan**, **Lesion Heatmap**, and **Frangi Vessel Segmentation**, with a live **Opacity Slider** to blend overlays over the original anatomy.
- **Built-in Patient Records & Reports** — Automatically logs every screening into a local CSV database (`data/patient_records.csv`) and exports clean text reports with one click.
- **100% Offline & Browser-Accessible via Docker** — No cloud APIs, no internet needed after setup, and works on Windows, macOS, and Linux directly inside your web browser.

---

## 🚀 Quick Start (Easiest Way — Docker)

> **No programming experience required!** You only need **Docker Desktop**.

### Step 1 — Install Docker Desktop (one-time)
1. Download and install **Docker Desktop**: [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)
2. Open **Docker Desktop** and wait until the status bar at the bottom-left says **Engine running**.

### Step 2 — Start Retina AI
- **On Windows:** Double-click **`start.bat`** inside the project folder.
- **On macOS / Linux:** Open a terminal in the project folder and run:
  ```bash
  ./start.sh
  ```
- **Or manually on any OS:**
  ```bash
  docker compose up -d --build
  ```

*(The very first launch downloads the dependencies and builds the container — this takes a few minutes. Every launch after that starts in a few seconds.)*

### Step 3 — Open the App in Your Browser
Open your web browser and go to:

👉 **[http://localhost:6080](http://localhost:6080)**

Wait ~10–15 seconds for the button on the left to change from **`LOADING AI MODELS…`** to **`⚡ START DIAGNOSIS`**.

### Step 4 — Analyse a Retinal Scan
1. *(Optional)* Enter the **Patient Name** and **Patient ID**.
2. Click **`📂 LOAD IMAGE`** and pick one of the included scans in **`samples/`** (or put your own `.jpg`/`.png` scans into the **`data/images/`** folder on your computer — they appear automatically inside the app!).
3. Click **`⚡ START DIAGNOSIS`**.
4. Use the **thumbnails** at the bottom and the **Layer Opacity slider** to inspect the heatmap and blood vessels.
5. Click **`📄 EXPORT REPORT`** to save a report to **`data/reports/`**, or switch to the **`📂 PATIENT RECORDS`** tab to view past screenings.

### Stopping the App
When you are done, run:
```bash
docker compose down
```
All your saved images, exported reports, and `patient_records.csv` stay safely on your computer inside the **`data/`** folder.

<details>
<summary><b>🇪🇬 دليل التشغيل السريع بالعربي (اضغط هنا)</b></summary>

1. **نزّل Docker Desktop (مرة واحدة بس):**
   حمّله من [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)، وثبّته، وافتحه لحد ما يظهر تحت على الشمال **Engine running**.
2. **شغّل البرنامج:**
   - على **ويندوز**: اضغط دبل كليك على ملف **`start.bat`**.
   - على **ماك أو لينكس**: افتح التيرمنال جوه الفولدر واكتب `./start.sh`.
   *(أول مرة بس هياخد شوية دقائق عشان يبني الكونتينر، بعد كده هيفتح في ثواني).*
3. **افتح المتصفح:**
   هتلاقي المتصفح فتح لوحده على **[http://localhost:6080](http://localhost:6080)** (أو افتحه بنفسك).
4. **استخدام البرنامج:**
   - استنى كام ثانية لحد ما الزرار يتحول إلى **`⚡ START DIAGNOSIS`**.
   - اضغط **`📂 LOAD IMAGE`** واختار صورة من فولدر **`samples`** للتجربة (أو حط صورك في فولدر **`data/images`** على جهازك وهتلاقيها جوه البرنامج تلقائي).
   - اضغط **`⚡ START DIAGNOSIS`** وشوف التشخيص والـ Heatmap والأوعية الدموية.
   - تقاريرك وسجل المرضى بيتحفظوا تلقائي على جهازك جوه فولدر **`data`**.
5. **لقفل البرنامج:** افتح التيرمنال في الفولدر واكتب `docker compose down`.

</details>

---

## 💻 Alternative: Running Locally with Python (No Docker)

If you prefer running the desktop app natively (Python **3.10 – 3.12**):

```bash
# 1. Create and activate a virtual environment
python -m venv .venv

# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Verify that all 4 models and packages are ready
python -m retina_ai check

# 4. Launch the desktop app
python -m retina_ai
```

### Command-Line Interface (CLI)
You can also run batch predictions directly from the terminal without opening the GUI:

```bash
python -m retina_ai predict samples/sample_01.jpg samples/sample_04.png --top 5
```

---

## 🖼️ Visualisation Modes

| Original Scan + HUD | Frangi Vessel Segmentation Overlay |
| :---: | :---: |
| ![Original Scan](docs/images/app_diagnostics.png) | ![Vessel Segmentation](docs/images/app_vessels.png) |

---

## 📄 Published IEEE Research & Benchmarks

> **Published in IEEE Xplore (ITC-Egypt 2026):**
> *"Basera: Structure-Aware Hybrid Explainable Retinal Disease Screening for Resource-Limited Settings"* — Amal Eldesoky, Moaaz Yasser, Paula Samy Oza, Ahmed Mahmoud, Omar Mekki, Manar Fathy Al-Sayed.
> 🔗 **[Read Full Paper on IEEE Xplore](https://ieeexplore.ieee.org/document/11765333)**

| Benchmark Metric | Baseline / Before | Basera Ensemble | Notes |
| :--- | :---: | :---: | :--- |
| **Overall Disease-Risk Triage AUC** | — | **0.946 AUC** | Evaluated across 3,200 fundus images (RFMiD) |
| **46-Pathology Mean AUC** | 0.689 | **0.744 AUC** | 4-tier EfficientNet + DenseNet ensemble with Binary Focal Loss |
| **Rare Pathology (Asteroid Hyalosis)** | 0.773 | **0.986 AUC** | Max-override fusion from specialized rare-disease detector |
| **Edge CPU Optimization** | — | **< 3s / 45 MB** | INT8 quantization + ONNX Runtime deployment target |

```mermaid
flowchart LR
    A[Fundus Image 224x224] --> B[Standard RGB / 255]
    A --> C[LAB CLAHE Enhancement]
    B --> D[EfficientNet-B0 Base<br/>Disease Risk]
    B --> E[DenseNet-121 Oversampled<br/>46-Pathology Backbone]
    B --> F[DenseNet-121 Sniper<br/>9 Rare Pathologies]
    C --> G[DenseNet-121 Scavenger<br/>Subtle Findings]
    D & E & F & G --> H[Max-Override Ensemble Fusion]
    H --> I[Grad-CAM Heatmap + Frangi Vessels + Triage Report]
```

---

## 🧠 How the AI System Works

Retina AI was trained on the **RFMiD (Retinal Fundus Multi-Disease Image Dataset)** covering 46 annotated labels with severe long-tail class imbalance. To catch both common and rare pathologies reliably, inference fuses **four Keras models** (`224 × 224` RGB input, sigmoid multi-label outputs):

| Role | Model File | Backbone | Output Head | Parameters | Preprocessing | Purpose |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **Base Generalist** | `best_retina_model.keras` | EfficientNet-B0 | 46 | 4.11 M | RGB `/ 255` | Overall *Disease Risk* score |
| **Main Backbone** | `best_densenet_oversampled.keras` | DenseNet-121 | 46 | 7.08 M | RGB `/ 255` | Primary 46-class predictions (trained on oversampled data) |
| **Sniper Specialist** | `best_sniper_model.keras` | DenseNet-121 | 9 | 7.05 M | RGB `/ 255` | Focused detector for 9 rare conditions (`AION, TV, ST, CWS, AH, PT, LS, CF, HR`) |
| **Scavenger Specialist** | `best_scavenger_model.keras` | DenseNet-121 | 46 | 7.08 M | LAB **CLAHE** + RGB `/ 255` | Contrast-enhanced specialist for subtle findings (`LS, TV, ST, CWS, AION`) |

### Ensemble Fusion Strategy
1. Start from the **DenseNet-121 Oversampled** 46-class probability vector.
2. Take the maximum of **Base (EfficientNet-B0)** and **DenseNet-121** for `Disease_Risk`.
3. Max-fuse the **Sniper** probabilities onto its 9 rare target classes.
4. Max-fuse the **Scavenger (CLAHE)** probabilities onto its 5 subtle target classes.
5. Rank all findings by confidence and flag `CRITICAL` when `Disease_Risk > 50%`.

### IEEE System Architecture

![Basera IEEE Architecture](docs/images/ieee_architecture.png)

*(Note: The original training notebooks are not included in this repository; the pretrained `.keras` weights in `models/` are ready for immediate offline inference.)*

<details>
<summary><b>📋 View all 46 supported diagnostic labels</b></summary>

| Code | Full Name | Code | Full Name |
| :--- | :--- | :--- | :--- |
| `Disease_Risk` | Overall Disease Risk | `CRS` | Chorioretinitis |
| `DR` | Diabetic Retinopathy | `EDN` | Exudates |
| `ARMD` | Age-Related Macular Degeneration | `RPEC` | RPE Changes |
| `MH` | Media Haze (Blurry View) | `MHL` | Macular Hole |
| `DN` | Drusen (Retinal Waste) | `RP` | Retinitis Pigmentosa |
| `MYA` | Myopia (High Nearsightedness) | `CWS` | Cotton Wool Spots |
| `BRVO` | Branch Retinal Vein Occlusion | `CB` | Coloboma |
| `TSLN` | Tessellation (Thin Retina) | `ODPM` | Optic Disc Pit |
| `ERM` | Epiretinal Membrane | `PRH` | Preretinal Hemorrhage |
| `LS` | Laser Scars (Past Surgery) | `MNF` | Myelinated Nerve Fibers |
| `MS` | Macular Scars | `HR` | Hemorrhagic Retinopathy |
| `CSR` | Central Serous Retinopathy | `CRAO` | Central Retinal Artery Occlusion |
| `ODC` | Optic Disc Cupping | `TD` | Tilted Disc |
| `CRVO` | Central Retinal Vein Occlusion | `CME` | Cystoid Macular Edema |
| `TV` | Tortuous Vessels (Twisted Veins) | `PTCR` | Choroidal Rupture |
| `AH` | Asteroid Hyalosis | `CF` | Choroidal Folds |
| `ODP` | Optic Disc Pallor | `VH` | Vitreous Hemorrhage |
| `ODE` | Optic Disc Edema (Swelling) | `MCA` | Macroaneurysm |
| `ST` | Striae / Structural Change | `VS` | Vasculitis |
| `AION` | Ischemic Optic Neuropathy | `BRAO` | Branch Retinal Artery Occlusion |
| `PT` | Parafoveal Telangiectasia | `PLQ` | Plaque |
| `RT` | Retinal Traction | `HPED` | Hard Exudates |
| `RS` | Retinitis | `CL` | Collaterals |

</details>

---

## 📁 Project Structure

```text
basera/
├── retina_ai/               # Main Python package
│   ├── __main__.py          # CLI entry point (gui / predict / check)
│   ├── config.py            # Paths, environment variables & constants
│   ├── labels.py            # 46 diagnostic codes & specialist targets
│   ├── inference.py         # Quad-model Keras loader & ensemble fusion
│   ├── vision.py            # CLAHE, HUD overlay, heatmap & Frangi vessels
│   ├── database.py          # CSV patient records manager
│   └── ui/                  # PyQt6 desktop interface
│       ├── main_window.py   # Diagnostics view, slider & report panel
│       ├── records_tab.py   # Patient records table tab
│       ├── widgets.py       # Thumbnail cards, chart canvas & image helpers
│       └── theme.py         # Dark medical-station stylesheet
├── models/                  # Pretrained .keras weights (tracked via Git LFS)
├── samples/                 # Sample fundus scans for quick testing
├── docker/                  # Container entrypoint & noVNC auto-connect page
├── docs/                    # App screenshots and architecture slides
├── data/                    # Runtime folder (images, reports, CSV — gitignored)
├── Dockerfile               # Browser-streamed PyQt6 container (Xvfb + noVNC)
├── docker-compose.yml       # One-command container & volume setup
├── start.bat / start.sh     # Double-click / one-command Docker launchers
├── requirements.txt         # Pinned Python dependencies
└── LICENSE                  # MIT License
```

---

## 🔧 Troubleshooting

- **`Docker Desktop is not running`**: Open Docker Desktop from the Start Menu / Applications, wait until it shows *Engine running*, then run `start.bat` / `start.sh` again.
- **Browser shows "Cannot connect" right after starting**: Wait 5–10 seconds for the virtual display to finish starting and refresh `http://localhost:6080`.
- **Where do I put my own retinal images when using Docker?** Drop them into `data/images/` in the project folder, then click **`📂 LOAD IMAGE`** in the app and choose `images` from the left sidebar of the file dialog.
- **Port `6080` is already in use**: Edit `docker-compose.yml` and change `"6080:6080"` to `"6081:6080"`, then open `http://localhost:6081`.

---

## 📄 License

Distributed under the **MIT License**. See [LICENSE](LICENSE) for more information.
