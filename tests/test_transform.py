"""Tests de extracción, reordenación y rotación."""

from pypdf import PdfReader

from pdftools.core.operations import extract_pages, reorder_pages, rotate_pages


def _widths(path):
    return [float(page.mediabox.width) for page in PdfReader(str(path)).pages]


def test_extract_keeps_selected_pages(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200, 300, 400])
    output = tmp_path / "extraido.pdf"

    result = extract_pages(source, output, "1,3")

    assert result.exists()
    assert _widths(result) == [100.0, 300.0]


def test_reorder_changes_order(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200, 300, 400])
    output = tmp_path / "ordenado.pdf"

    result = reorder_pages(source, output, "4,2,1,3")

    assert _widths(result) == [400.0, 200.0, 100.0, 300.0]


def test_rotate_selected_pages(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200, 300])
    output = tmp_path / "rotado.pdf"

    result = rotate_pages(source, output, pages="1,3", degrees=90)

    rotations = [page.rotation for page in PdfReader(str(result)).pages]
    assert rotations == [90, 0, 90]


def test_rotate_all_pages(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200])
    output = tmp_path / "rotado.pdf"

    result = rotate_pages(source, output, degrees=180)

    rotations = [page.rotation for page in PdfReader(str(result)).pages]
    assert rotations == [180, 180]
