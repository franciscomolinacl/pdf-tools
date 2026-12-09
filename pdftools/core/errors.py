"""Errores comunes del núcleo de PDF Tools."""


class PdfToolsError(Exception):
    """Error controlado de una operación PDF."""


class PageRangeError(PdfToolsError):
    """La especificación de páginas no es válida."""
