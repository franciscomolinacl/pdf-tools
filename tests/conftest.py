"""Fixtures compartidas: generación de PDFs de prueba."""

from __future__ import annotations

from pathlib import Path

import pytest
from pypdf import PdfWriter


def make_pdf(path: Path, widths: list[float]) -> Path:
    """Crea un PDF con páginas en blanco cuyo ancho codifica su índice."""
    writer = PdfWriter()
    for width in widths:
        writer.add_blank_page(width=width, height=500)
    with Path(path).open("wb") as handle:
        writer.write(handle)
    return Path(path)


@pytest.fixture
def pdf_factory():
    return make_pdf
