# Contributing to Basera

Thank you for your interest in contributing to **Basera**!

## Development Setup

1. Create and activate a Python 3.10–3.12 virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Verify model files and runtime dependencies:
   ```bash
   python -m retina_ai check
   ```
3. Or run via Docker Compose:
   ```bash
   docker compose up -d --build
   ```

## Pull Request Guidelines

- Keep `retina_ai/` modular (`inference.py`, `vision.py`, `labels.py`, `database.py`).
- Run `python -m retina_ai predict samples/sample_01.jpg --top 5` (or `python -m py_compile` across `retina_ai/`) before opening a PR so CI stays green.
- Never commit patient PHI, local `.env` files, or raw private datasets.

## Citation

If you use Basera in research, please cite the IEEE Xplore paper listed in [`CITATION.cff`](CITATION.cff) (`https://ieeexplore.ieee.org/document/11765333`).
