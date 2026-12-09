"""Extraer, reordenar y rotar páginas."""

from __future__ import annotations

from pathlib import Path

from pypdf import PdfWriter

from ..errors import PdfToolsError
from ..pages import normalize_degrees, parse_page_ranges
from ..pdfio import open_reader, write_pdf


def extract_pages(
    input: str | Path,
    output: str | Path,
    pages: str | None,
) -> Path:
    """Crea un PDF con las páginas indicadas, en el orden dado."""
    reader = open_reader(input)
    total = len(reader.pages)
    if total == 0:
        raise PdfToolsError("El PDF no contiene páginas.")
    indices = parse_page_ranges(pages, total)

    writer = PdfWriter()
    for index in indices:
        writer.add_page(reader.pages[index])
    return write_pdf(writer, output)


def reorder_pages(
    input: str | Path,
    output: str | Path,
    order: str,
) -> Path:
    """Reordena (y opcionalmente filtra) las páginas de un PDF."""
    reader = open_reader(input)
    total = len(reader.pages)
    if total == 0:
        raise PdfToolsError("El PDF no contiene páginas.")
    indices = parse_page_ranges(order, total)

    writer = PdfWriter()
    for index in indices:
        writer.add_page(reader.pages[index])
    return write_pdf(writer, output)


def rotate_pages(
    input: str | Path,
    output: str | Path,
    pages: str | None = "all",
    degrees: int = 90,
) -> Path:
    """Rota las páginas indicadas ``degrees`` grados en sentido horario."""
    reader = open_reader(input)
    total = len(reader.pages)
    if total == 0:
        raise PdfToolsError("El PDF no contiene páginas.")
    selected = set(parse_page_ranges(pages, total))
    angle = normalize_degrees(degrees)
    if angle == 0:
        raise PdfToolsError("La rotación no puede ser 0 grados.")

    writer = PdfWriter()
    for index, page in enumerate(reader.pages):
        writer.add_page(page.rotate(angle) if index in selected else page)
    return write_pdf(writer, output)
