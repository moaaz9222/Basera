"""Entry point.

    python -m retina_ai                      # open the desktop app
    python -m retina_ai predict IMAGE [...]  # analyse images from the terminal
    python -m retina_ai check                # verify that everything is installed
"""

import argparse
import sys


def run_gui() -> int:
    from PyQt6.QtGui import QFont
    from PyQt6.QtWidgets import QApplication

    from . import config
    from .ui.main_window import RetinaMainWindow
    from .ui.theme import APP_STYLESHEET

    app = QApplication(sys.argv)
    app.setApplicationName(config.APP_NAME)
    app.setFont(QFont("Segoe UI", 9))
    app.setStyleSheet(APP_STYLESHEET)
    window = RetinaMainWindow()
    if config.KIOSK_MODE:
        window.showFullScreen()
    else:
        window.show()
    return app.exec()


def run_predict(images: list[str], top: int) -> int:
    from .inference import RetinaSystem

    system = RetinaSystem()
    for path in images:
        results = system.analyze_image(path)
        print(f"\n=== {path}")
        if not results:
            print("   (could not read image)")
            continue
        for name, score in results[:top]:
            print(f"   {name:<40} {score:6.1%}")
    return 0


def run_check() -> int:
    from . import config

    ok = True
    print(f"Models folder: {config.MODELS_DIR}")
    for fname in config.MODEL_FILES.values():
        p = config.MODELS_DIR / fname
        exists = p.exists()
        ok &= exists
        size = f"{p.stat().st_size / 1e6:6.1f} MB" if exists else "MISSING"
        print(f"   [{'OK' if exists else '!!'}] {fname:<36} {size}")

    for mod in ("tensorflow", "cv2", "PyQt6", "skimage", "matplotlib"):
        try:
            __import__(mod)
            print(f"   [OK] import {mod}")
        except Exception as exc:  # noqa: BLE001
            ok = False
            print(f"   [!!] import {mod}: {exc}")

    if ok:
        from .inference import RetinaSystem
        system = RetinaSystem()
        ok = system.loaded_count == len(config.MODEL_FILES)
    print("\nAll good - the app is ready to run." if ok else "\nSomething is missing - see above.")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="retina_ai", description="Retina AI - fundus disease screening")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("gui", help="open the desktop application (default)")
    p = sub.add_parser("predict", help="analyse one or more images in the terminal")
    p.add_argument("images", nargs="+")
    p.add_argument("--top", type=int, default=8, help="how many findings to show")
    sub.add_parser("check", help="verify models and dependencies")
    args = parser.parse_args(argv)

    if args.cmd == "predict":
        return run_predict(args.images, args.top)
    if args.cmd == "check":
        return run_check()
    return run_gui()


if __name__ == "__main__":
    sys.exit(main())
