"""Marcas de agua y numeración de páginas."""

from __future__ import annotations

import math
from pathlib import Path

from pypdf import PdfWriter
from pypdf._page import PageObject
from pypdf.generic import (
    ByteStringObject,
    ContentStream,
    DictionaryObject,
    FloatObject,
    NameObject,
    NumberObject,
)

from ..errors import PdfToolsError
from ..pages import parse_page_ranges
from ..pdfio import open_reader, write_pdf

PAGE_NUMBER_POSITIONS = (
    "bottom-left",
    "bottom-center",
    "bottom-right",
    "top-left",
    "top-center",
    "top-right",
)

_WATERMARK_COLOR = (0.45, 0.45, 0.45)
_PAGE_NUMBER_COLOR = (0.25, 0.25, 0.25)


def add_watermark(
    input: str | Path,
    output: str | Path,
    text: str,
    *,
    pages: str | None = "all",
    opacity: float = 0.15,
    angle: float = 45.0,
    font_size: float | None = None,
) -> Path:
    """Añade una marca de agua de texto centrada en las páginas indicadas."""
    clean = text.strip()
    if not clean:
        raise PdfToolsError("Escribe el texto de la marca de agua.")
    if not 0.01 <= opacity <= 1.0:
        raise PdfToolsError("La opacidad debe estar entre 0.01 y 1.0.")
    if angle < -180 or angle > 180:
        raise PdfToolsError("El ángulo debe estar entre -180 y 180 grados.")
    if font_size is not None and font_size <= 0:
        font_size = None

    reader = open_reader(input)
    total = len(reader.pages)
    if total == 0:
        raise PdfToolsError("El PDF no contiene páginas.")
    selected = set(parse_page_ranges(pages, total))

    writer = PdfWriter()
    font_ref = _add_font(writer)
    opacity_ref = _add_opacity(writer, opacity)

    for index, source_page in enumerate(reader.pages):
        page = writer.add_page(source_page)
        if index in selected:
            _transfer_rotation(page)
            _stamp(
                page,
                writer,
                text=clean,
                font_ref=font_ref,
                opacity_ref=opacity_ref,
                font_size=font_size,
                color=_WATERMARK_COLOR,
                angle=angle,
                anchor="center",
            )

    _copy_metadata(reader, writer)
    return write_pdf(writer, output)


def add_page_numbers(
    input: str | Path,
    output: str | Path,
    *,
    pages: str | None = "all",
    position: str = "bottom-center",
    start: int = 1,
    font_size: float = 10.0,
) -> Path:
    """Añade «Página N de M» a las páginas indicadas."""
    if position not in PAGE_NUMBER_POSITIONS:
        raise PdfToolsError(f"Posición desconocida: {position}.")
    if start < 0:
        raise PdfToolsError("El número inicial no puede ser negativo.")
    if not 4 <= font_size <= 200:
        raise PdfToolsError("El tamaño de fuente debe estar entre 4 y 200.")

    reader = open_reader(input)
    total = len(reader.pages)
    if total == 0:
        raise PdfToolsError("El PDF no contiene páginas.")
    selected = set(parse_page_ranges(pages, total))

    writer = PdfWriter()
    font_ref = _add_font(writer)
    opacity_ref = _add_opacity(writer, 1.0)

    for index, source_page in enumerate(reader.pages):
        page = writer.add_page(source_page)
        if index not in selected:
            continue

        _transfer_rotation(page)
        text = f"Página {start + index} de {total}"
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        x, y = _page_number_point(width, height, text, font_size, position)
        _stamp(
            page,
            writer,
            text=text,
            font_ref=font_ref,
            opacity_ref=opacity_ref,
            font_size=font_size,
            color=_PAGE_NUMBER_COLOR,
            angle=0.0,
            anchor="point",
            x=x,
            y=y,
        )

    _copy_metadata(reader, writer)
    return write_pdf(writer, output)


def _add_font(writer: PdfWriter):
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
            NameObject("/Encoding"): NameObject("/WinAnsiEncoding"),
        }
    )
    return writer._add_object(font)  # noqa: SLF001 - API estable de pypdf


def _add_opacity(writer: PdfWriter, opacity: float):
    state = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/ExtGState"),
            NameObject("/ca"): FloatObject(opacity),
            NameObject("/CA"): FloatObject(opacity),
        }
    )
    return writer._add_object(state)  # noqa: SLF001


def _transfer_rotation(page: PageObject) -> None:
    """Convierte /Rotate en contenido para poder superponer texto recto."""
    try:
        if int(page.rotation) % 360:
            page.transfer_rotation_to_content()
    except Exception:  # noqa: BLE001 - PDFs antiguos con rotaciones raras
        pass


def _estimate_width(text: str, font_size: float) -> float:
    # Anchura media de Helvetica; suficiente para centrar y alinear.
    return max(len(text), 1) * font_size * 0.52


def _page_number_point(
    width: float,
    height: float,
    text: str,
    font_size: float,
    position: str,
) -> tuple[float, float]:
    margin = 24.0
    text_width = _estimate_width(text, font_size)
    if position.endswith("left"):
        x = margin
    elif position.endswith("right"):
        x = width - margin - text_width
    else:
        x = (width - text_width) / 2
    y = margin if position.startswith("bottom") else height - margin - font_size
    return x, y


def _stamp(
    page: PageObject,
    writer: PdfWriter,
    *,
    text: str,
    font_ref,
    opacity_ref,
    font_size: float | None,
    color: tuple[float, float, float],
    angle: float,
    anchor: str,
    x: float | None = None,
    y: float | None = None,
) -> None:
    width = float(page.mediabox.width)
    height = float(page.mediabox.height)
    size = float(font_size) if font_size else _auto_font_size(text, width, height)
    text_width = _estimate_width(text, size)

    radians = math.radians(angle)
    cos, sin = math.cos(radians), math.sin(radians)

    if anchor == "center":
        cx, cy = width / 2, height / 2
        # Centra el rectángulo aproximado del texto alrededor del centro.
        local_x, local_y = text_width / 2, size * 0.3
        tx = cx - (cos * local_x - sin * local_y)
        ty = cy - (sin * local_x + cos * local_y)
    else:
        tx = 0.0 if x is None else float(x)
        ty = 0.0 if y is None else float(y)

    overlay = PageObject.create_blank_page(pdf=writer, width=width, height=height)
    overlay[NameObject("/Resources")] = DictionaryObject(
        {
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font_ref}),
            NameObject("/ExtGState"): DictionaryObject(
                {NameObject("/GS1"): opacity_ref}
            ),
        }
    )

    stream = ContentStream(None, writer)
    stream.operations = [
        ([], b"q"),
        ([NameObject("/GS1")], b"gs"),
        ([], b"BT"),
        ([NameObject("/F1"), NumberObject(size)], b"Tf"),
        (
            [FloatObject(color[0]), FloatObject(color[1]), FloatObject(color[2])],
            b"rg",
        ),
        (
            [
                FloatObject(cos),
                FloatObject(sin),
                FloatObject(-sin),
                FloatObject(cos),
                FloatObject(tx),
                FloatObject(ty),
            ],
            b"Tm",
        ),
        ([ByteStringObject(text.encode("cp1252", errors="replace"))], b"Tj"),
        ([], b"ET"),
        ([], b"Q"),
    ]
    overlay[NameObject("/Contents")] = writer._add_object(stream)  # noqa: SLF001
    page.merge_page(overlay)


def _auto_font_size(text: str, width: float, height: float) -> float:
    diagonal = math.hypot(width, height)
    size = diagonal / max(len(text) * 0.55, 1.0) * 0.9
    return max(12.0, min(90.0, size))


def _copy_metadata(reader, writer: PdfWriter) -> None:
    info = getattr(reader, "metadata", None)
    if not info:
        return
    metadata = {str(key): str(value) for key, value in info.items() if value is not None}
    if metadata:
        writer.add_metadata(metadata)
