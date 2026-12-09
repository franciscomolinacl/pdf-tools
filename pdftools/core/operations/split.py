"""Dividir un PDF en varios archivos."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from pypdf import PdfWriter

from ..errors import PdfToolsError
from ..pages import parse_page_ranges
from ..pdfio import open_reader, unique_path, write_pdf

VALID_MODES = ("each", "every", "ranges")


def split_pdf(
    input: str | Path,
    output_dir: str | Path,
    mode: str = "each",
    every: int | None = None,
    ranges: Sequence[str] | None = None,
    prefix: str | None = None,
) -> list[Path]:
    """Divide ``input`` y devuelve la lista de archivos generados.

    Modos:
      - ``each``: un archivo por página.
      - ``every``: bloques de ``every`` páginas.
      - ``ranges``: un archivo por cada especificación de ``ranges``
        (p. ej. ``["1-3", "5-7"]``).
    """
    if mode not in VALID_MODES:
        raise PdfToolsError(f"Modo de división desconocido: '{mode}'.")

    source = Path(input)
    reader = open_reader(source)
    total = len(reader.pages)
    if total == 0:
        raise PdfToolsError("El PDF no contiene páginas.")

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    base = prefix or source.stem

    chunks: list[tuple[str, list[int]]] = []
    if mode == "each":
        for index in range(total):
            chunks.append((f"{base}_pagina_{index + 1:03d}.pdf", [index]))
    elif mode == "every":
        if not every or every < 1:
            raise PdfToolsError("Indica cuántas páginas por archivo (>= 1).")
        for start in range(0, total, every):
            pages = list(range(start, min(start + every, total)))
            last = pages[-1] + 1
            chunks.append((f"{base}_paginas_{start + 1:03d}-{last:03d}.pdf", pages))
    else:
        specs = [item for item in (ranges or []) if str(item).strip()]
        if not specs:
            raise PdfToolsError("Indica al menos un rango de páginas.")
        for spec in specs:
            pages = parse_page_ranges(spec, total)
            label = (
                str(spec).strip().replace(",", "_").replace(" ", "").replace("-", "_")
            )
            chunks.append((f"{base}_{label}.pdf", pages))

    outputs: list[Path] = []
    for name, indices in chunks:
        writer = PdfWriter()
        for index in indices:
            writer.add_page(reader.pages[index])
        outputs.append(write_pdf(writer, unique_path(out_dir / name)))
    return outputs
