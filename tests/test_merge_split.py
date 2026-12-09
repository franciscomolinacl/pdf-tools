"""Tests de unir y dividir."""

from pypdf import PdfReader

from pdftools.core.operations import merge_pdfs, split_pdf


def test_merge_two_pdfs(pdf_factory, tmp_path):
    first = pdf_factory(tmp_path / "a.pdf", [100, 200])
    second = pdf_factory(tmp_path / "b.pdf", [300, 400, 500])
    output = tmp_path / "unido.pdf"

    result = merge_pdfs([first, second], output)

    assert result == output
    assert result.exists()
    assert len(PdfReader(str(result)).pages) == 5


def test_merge_requires_two_files(pdf_factory, tmp_path):
    only = pdf_factory(tmp_path / "a.pdf", [100])
    try:
        merge_pdfs([only], tmp_path / "x.pdf")
    except Exception as exc:  # noqa: BLE001
        assert "dos" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("Debía fallar con un solo PDF")


def test_split_each_page(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200, 300, 400])
    outputs = split_pdf(source, tmp_path / "salida", mode="each")

    assert len(outputs) == 4
    for output in outputs:
        assert output.exists()
        assert len(PdfReader(str(output)).pages) == 1


def test_split_every_two_pages(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200, 300, 400, 500])
    outputs = split_pdf(source, tmp_path / "salida", mode="every", every=2)

    assert len(outputs) == 3
    assert len(PdfReader(str(outputs[0])).pages) == 2
    assert len(PdfReader(str(outputs[2])).pages) == 1


def test_split_by_ranges(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200, 300, 400, 500])
    outputs = split_pdf(
        source, tmp_path / "salida", mode="ranges", ranges=["1-2", "4-5"]
    )

    assert len(outputs) == 2
    assert len(PdfReader(str(outputs[0])).pages) == 2
    assert len(PdfReader(str(outputs[1])).pages) == 2
