"""Lectura/escritura de PDFs con manejo de errores común."""

from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader, PdfWriter

from .errors import PdfToolsError


def open_reader(path: str | Path) -> PdfReader:
    """Abre un PDF y desbloquea los que no tengan contraseña."""
    pdf_path = Path(path)
    if not pdf_path.is_file():
        raise PdfToolsError(f"No existe el archivo: {pdf_path}")

    try:
        reader = PdfReader(str(pdf_path))
    except Exception as exc:  # noqa: BLE001 - se reexpone con contexto
        raise PdfToolsError(
            f"No se pudo abrir el PDF '{pdf_path.name}': {exc}"
        ) from exc

    if reader.is_encrypted:
        try:
            unlocked = reader.decrypt("")
        except Exception:  # noqa: BLE001
            unlocked = 0
        if not unlocked:
            raise PdfToolsError(
                f"El PDF '{pdf_path.name}' está protegido con contraseña."
            )
    return reader


def write_pdf(writer: PdfWriter, output: str | Path) -> Path:
    """Escribe un ``PdfWriter`` y devuelve la ruta final (siempre .pdf)."""
    out_path = Path(output)
    if out_path.suffix.lower() != ".pdf":
        out_path = out_path.with_suffix(".pdf")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as handle:
        writer.write(handle)
    return out_path


def unique_path(path: str | Path) -> Path:
    """Evita sobrescribir: añade ' (2)', ' (3)'… si el archivo ya existe."""
    candidate = Path(path)
    if not candidate.exists():
        return candidate
    parent, stem, suffix = candidate.parent, candidate.stem, candidate.suffix
    counter = 2
    while True:
        alternative = parent / f"{stem} ({counter}){suffix}"
        if not alternative.exists():
            return alternative
        counter += 1
