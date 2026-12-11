"""Tests de las operaciones de la versión 2."""

import pikepdf
import pypdfium2 as pdfium
import pytest
from pypdf import PdfReader

from pdftools.core.errors import PdfToolsError
from pdftools.core.operations import (
    add_page_numbers,
    add_watermark,
    compress_pdf,
    protect_pdf,
    unprotect_pdf,
)


def _non_white_pixels(path, page_index=0):
    pdf = pdfium.PdfDocument(str(path))
    try:
        image = pdf[page_index].render(scale=1).to_pil()
        try:
            colors = image.convert("RGB").getcolors(maxcolors=1_000_000)
        finally:
            image.close()
    finally:
        pdf.close()
    return sum(count for count, color in colors if color != (255, 255, 255))


def test_compress_lossless_keeps_pages(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200, 300])
    output = tmp_path / "comprimido.pdf"

    result = compress_pdf(source, output)

    assert result.exists()
    assert len(PdfReader(str(result)).pages) == 3


def test_compress_raster_keeps_pages(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200])
    output = tmp_path / "raster.pdf"

    result = compress_pdf(source, output, mode="raster", dpi=72, quality=60)

    assert result.exists()
    assert len(PdfReader(str(result)).pages) == 2


def test_compress_rejects_unknown_mode(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100])
    with pytest.raises(PdfToolsError):
        compress_pdf(source, tmp_path / "x.pdf", mode="magia")


def test_watermark_adds_visible_content(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [300])
    output = tmp_path / "marca.pdf"

    result = add_watermark(source, output, "BORRADOR", opacity=0.4)

    assert result.exists()
    assert _non_white_pixels(result) > 0


def test_watermark_requires_text(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [300])
    with pytest.raises(PdfToolsError):
        add_watermark(source, tmp_path / "x.pdf", "   ")


def test_page_numbers_adds_visible_content(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [300, 300])
    output = tmp_path / "numerado.pdf"

    result = add_page_numbers(source, output, start=5)

    assert result.exists()
    assert _non_white_pixels(result) > 0
    assert _non_white_pixels(result, page_index=1) > 0


def test_page_numbers_reject_invalid_position(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [300])
    with pytest.raises(PdfToolsError):
        add_page_numbers(source, tmp_path / "x.pdf", position="centro")


def test_protect_and_unprotect(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200])
    protected = tmp_path / "protegido.pdf"
    unprotected = tmp_path / "libre.pdf"

    result = protect_pdf(source, protected, "clave-segura")

    assert result.exists()
    with pytest.raises(pikepdf.PasswordError):
        pikepdf.open(protected)
    with pikepdf.open(protected, password="clave-segura") as pdf:
        assert len(pdf.pages) == 2

    unprotect_pdf(protected, unprotected, "clave-segura")

    with pikepdf.open(unprotected) as pdf:
        assert not pdf.is_encrypted
        assert len(pdf.pages) == 2


def test_unprotect_with_wrong_password(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100])
    protected = tmp_path / "protegido.pdf"
    protect_pdf(source, protected, "clave-segura")

    with pytest.raises(PdfToolsError):
        unprotect_pdf(protected, tmp_path / "libre.pdf", "incorrecta")


def test_unprotect_plain_pdf_fails(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100])
    with pytest.raises(PdfToolsError):
        unprotect_pdf(source, tmp_path / "libre.pdf")
