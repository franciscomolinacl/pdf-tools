"""Conversión entre imágenes y PDF."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import img2pdf
from PIL import Image
import pypdfium2 as pdfium

from ..errors import PdfToolsError
from ..pages import parse_page_ranges

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp", ".gif"}


def images_to_pdf(
    images: Sequence[str | Path],
    output: str | Path,
) -> Path:
    """Convierte una o varias imágenes en un único PDF."""
    paths = [Path(item) for item in images]
    if not paths:
        raise PdfToolsError("Selecciona al menos una imagen.")
    for path in paths:
        if not path.is_file():
            raise PdfToolsError(f"No existe la imagen: {path}")

    out_path = Path(output)
    if out_path.suffix.lower() != ".pdf":
        out_path = out_path.with_suffix(".pdf")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        data = img2pdf.convert([str(path) for path in paths])
    except Exception:  # noqa: BLE001 - fallback para alfa/formatos raros
        return _images_to_pdf_pillow(paths, out_path)

    out_path.write_bytes(data)
    return out_path


def _images_to_pdf_pillow(paths: list[Path], out_path: Path) -> Path:
    """Fallback con Pillow (aplana transparencia y recomprime)."""
    opening = Image.open(paths[0]).convert("RGB")
    try:
        rest = [Image.open(path).convert("RGB") for path in paths[1:]]
        try:
            opening.save(
                out_path,
                "PDF",
                resolution=150.0,
                save_all=True,
                append_images=rest,
            )
        finally:
            for image in rest:
                image.close()
    finally:
        opening.close()
    return out_path


def pdf_to_images(
    input: str | Path,
    output_dir: str | Path,
    dpi: int = 150,
    image_format: str = "png",
    pages: str | None = "all",
) -> list[Path]:
    """Renderiza las páginas de un PDF a imágenes PNG/JPG."""
    fmt = image_format.lower().lstrip(".")
    if fmt == "jpeg":
        fmt = "jpg"
    if fmt not in ("png", "jpg"):
        raise PdfToolsError("Formato de imagen no soportado (usa png o jpg).")
    if dpi < 36 or dpi > 1200:
        raise PdfToolsError("El DPI debe estar entre 36 y 1200.")

    source = Path(input)
    if not source.is_file():
        raise PdfToolsError(f"No existe el archivo: {source}")

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    pdf = pdfium.PdfDocument(str(source))
    try:
        total = len(pdf)
        if total == 0:
            raise PdfToolsError("El PDF no contiene páginas.")
        indices = parse_page_ranges(pages, total)
        scale = dpi / 72.0
        outputs: list[Path] = []
        for index in indices:
            page = pdf[index]
            try:
                bitmap = page.render(scale=scale)
                image = bitmap.to_pil()
                try:
                    suffix = f"{source.stem}_pagina_{index + 1:03d}.{fmt}"
                    output = out_dir / suffix
                    counter = 2
                    while output.exists():
                        output = out_dir / (
                            f"{source.stem}_pagina_{index + 1:03d} ({counter}).{fmt}"
                        )
                        counter += 1
                    save_kwargs = {"quality": 90} if fmt == "jpg" else {}
                    image.save(output, **save_kwargs)
                    outputs.append(output)
                finally:
                    image.close()
            finally:
                page.close()
        return outputs
    finally:
        pdf.close()
