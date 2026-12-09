"""Unir varios PDFs en uno solo."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from pypdf import PdfWriter

from ..errors import PdfToolsError
from ..pdfio import open_reader, write_pdf


def merge_pdfs(inputs: Sequence[str | Path], output: str | Path) -> Path:
    """Une ``inputs`` en ``output`` respetando el orden indicado."""
    paths = [Path(item) for item in inputs]
    if len(paths) < 2:
        raise PdfToolsError("Se necesitan al menos dos PDFs para unir.")

    writer = PdfWriter()
    expected_pages = 0
    for path in paths:
        reader = open_reader(path)
        expected_pages += len(reader.pages)
        for page in reader.pages:
            writer.add_page(page)

    if expected_pages == 0:
        raise PdfToolsError("Los PDFs de entrada no contienen páginas.")

    return write_pdf(writer, output)
