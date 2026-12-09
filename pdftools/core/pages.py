"""Utilidades de parseo y validación de páginas."""

from __future__ import annotations

from .errors import PageRangeError, PdfToolsError


def parse_page_ranges(spec: str | None, total: int) -> list[int]:
    """Convierte una especificación 1-based en una lista de índices 0-based.

    Formatos aceptados: ``all``, ``*``, ``1``, ``1,3,5``, ``2-4``, ``1-3,7``.
    Un rango abierto (``-3`` o ``4-``) se interpreta contra el total de páginas.
    Se conserva el orden indicado y se permiten duplicados.
    """
    if spec is None:
        return list(range(total))

    text = str(spec).strip().lower()
    if text in ("", "all", "*", "todas", "todo"):
        return list(range(total))

    pages: list[int] = []
    for raw_part in text.split(","):
        part = raw_part.strip()
        if not part:
            continue
        try:
            if "-" in part:
                start_text, end_text = part.split("-", 1)
                start = int(start_text) if start_text.strip() else 1
                end = int(end_text) if end_text.strip() else total
                if start > end:
                    raise PageRangeError(f"Rango de páginas inválido: '{part}'.")
                pages.extend(range(start - 1, end))
            else:
                pages.append(int(part) - 1)
        except ValueError as exc:
            raise PageRangeError(
                f"Especificación de páginas inválida: '{part}'."
            ) from exc

    if not pages:
        raise PageRangeError("No se indicó ninguna página.")

    for page in pages:
        if page < 0 or page >= total:
            raise PageRangeError(
                f"La página {page + 1} está fuera de rango "
                f"(el PDF tiene {total} páginas)."
            )
    return pages


def normalize_degrees(degrees: int) -> int:
    """Valida y normaliza una rotación a 0, 90, 180 o 270 grados."""
    if degrees % 90 != 0:
        raise PdfToolsError("La rotación debe ser múltiplo de 90 grados.")
    return degrees % 360
