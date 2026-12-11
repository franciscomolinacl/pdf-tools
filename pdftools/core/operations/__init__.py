"""Operaciones PDF del núcleo, agrupadas por tipo."""

from .convert import images_to_pdf, pdf_to_images
from .markup import PAGE_NUMBER_POSITIONS, add_page_numbers, add_watermark
from .merge import merge_pdfs
from .metadata import get_metadata, set_metadata
from .optimize import COMPRESSION_MODES, compress_pdf
from .security import protect_pdf, unprotect_pdf
from .split import split_pdf
from .transform import extract_pages, reorder_pages, rotate_pages

__all__ = [
    "COMPRESSION_MODES",
    "PAGE_NUMBER_POSITIONS",
    "merge_pdfs",
    "split_pdf",
    "extract_pages",
    "reorder_pages",
    "rotate_pages",
    "images_to_pdf",
    "pdf_to_images",
    "get_metadata",
    "set_metadata",
    "compress_pdf",
    "add_watermark",
    "add_page_numbers",
    "protect_pdf",
    "unprotect_pdf",
]
