"""Compresión y optimización de PDFs."""

from __future__ import annotations

import io
from pathlib import Path

import img2pdf
import pypdfium2 as pdfium
from PIL import Image
from pypdf import PdfWriter

from ..errors import PdfToolsError
from ..pdfio import open_reader, write_pdf

COMPRESSION_MODES = ("lossless", "raster")


def compress_pdf(
    input: str | Path,
    output: str | Path,
    *,
    mode: str = "lossless",
    dpi: int = 150,
    quality: int = 80,
) -> Path:
    """Reduce el tamaño de un PDF.

    ``lossless`` recomprime flujos y elimina objetos duplicados sin perder
    calidad. ``raster`` vuelve a renderizar cada página como JPEG, lo que
    reduce mucho archivos escaneados pero convierte el texto en imagen.
    """
    if mode not in COMPRESSION_MODES:
        raise PdfToolsError(f"Modo de compresión desconocido: {mode}.")
    source = Path(input)
    if not source.is_file():
        raise PdfToolsError(f"No existe el archivo: {source}")

    if mode == "raster":
        if not 36 <= dpi <= 600:
            raise PdfToolsError("El DPI debe estar entre 36 y 600.")
        if not 1 <= quality <= 95:
            raise PdfToolsError("La calidad JPEG debe estar entre 1 y 95.")
        return _compress_raster(source, output, dpi, quality)
    return _compress_lossless(source, output)


def _compress_lossless(source: Path, output: str | Path) -> Path:
    reader = open_reader(source)
    if len(reader.pages) == 0:
        raise PdfToolsError("El PDF no contiene páginas.")

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)

    for page in writer.pages:
        try:
            page.compress_content_streams()
        except Exception:  # noqa: BLE001 - contenido no comprimible
            continue
    try:
        writer.compress_identical_objects()
    except Exception:  # noqa: BLE001 - PDFs con estructura atípica
        pass

    _copy_metadata(reader, writer)
    return write_pdf(writer, output)


def _compress_raster(
    source: Path,
    output: str | Path,
    dpi: int,
    quality: int,
) -> Path:
    out_path = Path(output)
    if out_path.suffix.lower() != ".pdf":
        out_path = out_path.with_suffix(".pdf")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    pdf = pdfium.PdfDocument(str(source))
    try:
        if len(pdf) == 0:
            raise PdfToolsError("El PDF no contiene páginas.")

        images: list[bytes] = []
        scale = dpi / 72.0
        for page in pdf:
            try:
                bitmap = page.render(scale=scale)
                image = bitmap.to_pil()
                try:
                    image = _flatten_image(image)
                    buffer = io.BytesIO()
                    image.save(
                        buffer,
                        "JPEG",
                        quality=quality,
                        optimize=True,
                        dpi=(dpi, dpi),
                    )
                    images.append(buffer.getvalue())
                finally:
                    image.close()
            finally:
                page.close()

        data = img2pdf.convert(images)
    except PdfToolsError:
        raise
    except Exception as exc:  # noqa: BLE001 - se reexpone con contexto
        raise PdfToolsError(f"No se pudo comprimir el PDF: {exc}") from exc
    finally:
        pdf.close()

    out_path.write_bytes(data)
    return out_path


def _flatten_image(image: Image.Image) -> Image.Image:
    """Convierte a RGB y aplana transparencia sobre blanco."""
    has_alpha = image.mode in ("RGBA", "LA") or (
        image.mode == "P" and "transparency" in image.info
    )
    if not has_alpha:
        return image.convert("RGB")

    rgba = image.convert("RGBA")
    background = Image.new("RGB", rgba.size, "white")
    background.paste(rgba, mask=rgba.getchannel("A"))
    rgba.close()
    return background


def _copy_metadata(reader, writer: PdfWriter) -> None:
    info = getattr(reader, "metadata", None)
    if not info:
        return
    metadata = {str(key): str(value) for key, value in info.items() if value is not None}
    if metadata:
        writer.add_metadata(metadata)
