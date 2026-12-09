"""Tests de conversión imágenes <-> PDF y metadatos."""

from PIL import Image
from pypdf import PdfReader

from pdftools.core.operations import (
    get_metadata,
    images_to_pdf,
    pdf_to_images,
    set_metadata,
)


def _make_image(path, color, size=(120, 90)):
    Image.new("RGB", size, color).save(path)
    return path


def test_images_to_pdf(tmp_path):
    first = _make_image(tmp_path / "a.png", "red")
    second = _make_image(tmp_path / "b.png", "blue")
    output = tmp_path / "imagenes.pdf"

    result = images_to_pdf([first, second], output)

    assert result.exists()
    assert len(PdfReader(str(result)).pages) == 2


def test_pdf_to_images(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200])
    out_dir = tmp_path / "imagenes"

    outputs = pdf_to_images(source, out_dir, dpi=72, image_format="png")

    assert len(outputs) == 2
    for output in outputs:
        assert output.exists()
        assert output.suffix == ".png"
        with Image.open(output) as image:
            assert image.width > 0


def test_pdf_to_images_only_selected_page(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200, 300])
    outputs = pdf_to_images(source, tmp_path / "img", pages="2", dpi=72)
    assert len(outputs) == 1
    assert "pagina_002" in outputs[0].name


def test_set_and_get_metadata(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100])
    output = tmp_path / "meta.pdf"

    set_metadata(source, output, title="Mi documento", author="Ada Lovelace")

    metadata = get_metadata(output)
    assert metadata.get("Título") == "Mi documento"
    assert metadata.get("Autor") == "Ada Lovelace"
