"""PDF Tools: núcleo de operaciones PDF independiente de la interfaz."""

__version__ = "0.2.0"

from .core.errors import PdfToolsError, PageRangeError

__all__ = ["__version__", "PdfToolsError", "PageRangeError"]
