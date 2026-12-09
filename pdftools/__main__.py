"""``python -m pdftools`` abre la interfaz gráfica."""

from __future__ import annotations

import sys


def _main() -> int:
    try:
        from .gui.app import main
    except ImportError:
        print(
            "La interfaz gráfica requiere PySide6. Instálala con:\n"
            '  python -m pip install -e ".[gui]"\n'
            "Mientras tanto puedes usar la CLI: python -m pdftools.cli --help",
            file=sys.stderr,
        )
        return 1
    return main()


if __name__ == "__main__":
    raise SystemExit(_main())
