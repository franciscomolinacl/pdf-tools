"""Arranque de la aplicación de escritorio."""

from __future__ import annotations

import sys
from importlib import resources
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from .. import __version__
from .main_window import MainWindow


def _icon_path() -> str | None:
    """Localiza el icono tanto en desarrollo como empaquetado."""
    try:
        ref = resources.files("pdftools.gui").joinpath("assets/pdftools.png")
        if ref.is_file():
            return str(ref)
    except Exception:  # noqa: BLE001 - entorno congelado sin recursos
        pass

    candidates = [Path(__file__).resolve().parent / "assets" / "pdftools.png"]
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        candidates.append(base / "pdftools" / "gui" / "assets" / "pdftools.png")

    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return None


def main(argv: list[str] | None = None) -> int:
    app = QApplication(sys.argv if argv is None else argv)
    app.setApplicationName("PDF Tools")
    app.setApplicationVersion(__version__)
    app.setDesktopFileName("pdftools")

    icon = _icon_path()
    if icon:
        app.setWindowIcon(QIcon(icon))

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
