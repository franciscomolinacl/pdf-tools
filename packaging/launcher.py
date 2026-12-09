"""Punto de entrada para empaquetar con PyInstaller/Nuitka."""

from __future__ import annotations

import sys


def main() -> int:
    # ``PDFTools --cli ...`` reutiliza el mismo binario como CLI.
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        from pdftools.cli import main as cli_main

        return cli_main(sys.argv[2:])

    from pdftools.gui.app import main as gui_main

    return gui_main()


if __name__ == "__main__":
    raise SystemExit(main())
