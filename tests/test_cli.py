"""Tests de la CLI sobre las operaciones principales."""

from pypdf import PdfReader

from pdftools.cli import main


def test_cli_merge(pdf_factory, tmp_path):
    first = pdf_factory(tmp_path / "a.pdf", [100, 200])
    second = pdf_factory(tmp_path / "b.pdf", [300])
    output = tmp_path / "unido.pdf"

    code = main(["merge", "-o", str(output), str(first), str(second)])

    assert code == 0
    assert len(PdfReader(str(output)).pages) == 3


def test_cli_split_every(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100, 200, 300])
    out_dir = tmp_path / "trozos"

    code = main(
        ["split", str(source), "-o", str(out_dir), "--mode", "every", "--every", "2"]
    )

    assert code == 0
    assert len(list(out_dir.glob("*.pdf"))) == 2


def test_cli_metadata_json(pdf_factory, tmp_path, capsys):
    source = pdf_factory(tmp_path / "doc.pdf", [100])
    from pdftools.core.operations import set_metadata

    enriched = tmp_path / "meta.pdf"
    set_metadata(source, enriched, title="Hola")

    code = main(["metadata", str(enriched), "--json"])

    assert code == 0
    assert "Hola" in capsys.readouterr().out


def test_cli_error_returns_one(pdf_factory, tmp_path):
    source = pdf_factory(tmp_path / "doc.pdf", [100])
    code = main(["extract", str(source), "-o", str(tmp_path / "x.pdf"), "--pages", "9"])
    assert code == 1
