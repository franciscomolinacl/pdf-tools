"""Leer y escribir metadatos de un PDF."""

from __future__ import annotations

from pathlib import Path

from pypdf import PdfWriter

from ..pdfio import open_reader, write_pdf

_INFO_FIELDS = {
    "/Title": ("Título", "title"),
    "/Author": ("Autor", "author"),
    "/Subject": ("Asunto", "subject"),
    "/Creator": ("Creador", "creator"),
    "/Producer": ("Productor", "producer"),
    "/Keywords": ("Palabras clave", "keywords"),
    "/CreationDate": ("Fecha de creación", "creation_date"),
    "/ModDate": ("Última modificación", "modification_date"),
}


def get_metadata(input: str | Path) -> dict[str, str]:
    """Devuelve los metadatos legibles del PDF (solo campos presentes)."""
    reader = open_reader(input)
    info = reader.metadata
    if info is None:
        return {}

    result: dict[str, str] = {}
    for raw_key, (label, attribute) in _INFO_FIELDS.items():
        value = None
        try:
            value = getattr(info, attribute, None)
        except Exception:  # noqa: BLE001 - fechas corruptas en PDFs reales
            value = None
        if value is None:
            value = info.get(raw_key)
        if value not in (None, ""):
            result[label] = str(value)
    return result


def set_metadata(
    input: str | Path,
    output: str | Path,
    *,
    title: str | None = None,
    author: str | None = None,
    subject: str | None = None,
    creator: str | None = None,
    keywords: str | None = None,
    producer: str | None = None,
) -> Path:
    """Copia el PDF actualizando los metadatos indicados."""
    reader = open_reader(input)

    metadata: dict[str, str] = {}
    if reader.metadata is not None:
        for raw_key in _INFO_FIELDS:
            existing = reader.metadata.get(raw_key)
            if existing is not None:
                metadata[raw_key] = str(existing)

    updates = {
        "/Title": title,
        "/Author": author,
        "/Subject": subject,
        "/Creator": creator,
        "/Keywords": keywords,
        "/Producer": producer,
    }
    for raw_key, value in updates.items():
        if value is not None:
            metadata[raw_key] = value

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.add_metadata(metadata)
    return write_pdf(writer, output)
