"""Protección y desprotección de PDFs con contraseña."""

from __future__ import annotations

import secrets
from pathlib import Path

import pikepdf

from ..errors import PdfToolsError


def protect_pdf(
    input: str | Path,
    output: str | Path,
    password: str,
    *,
    owner_password: str | None = None,
    allow_printing: bool = True,
    allow_copying: bool = True,
) -> Path:
    """Cifra el PDF con AES-256 y una contraseña de apertura."""
    if not password:
        raise PdfToolsError("Indica una contraseña para proteger el PDF.")

    source = Path(input)
    if not source.is_file():
        raise PdfToolsError(f"No existe el archivo: {source}")
    out_path = _pdf_path(output)

    owner = owner_password or secrets.token_urlsafe(24)
    permissions = pikepdf.Permissions(
        accessibility=True,
        extract=bool(allow_copying),
        modify_annotation=False,
        modify_assembly=False,
        modify_form=False,
        modify_other=False,
        print_lowres=bool(allow_printing),
        print_highres=bool(allow_printing),
    )

    try:
        with pikepdf.open(source, allow_overwriting_input=True) as pdf:
            pdf.save(
                out_path,
                encryption=pikepdf.Encryption(
                    owner=owner,
                    user=password,
                    R=6,
                    allow=permissions,
                    aes=True,
                ),
            )
    except pikepdf.PasswordError as exc:
        raise PdfToolsError(
            "El PDF ya está protegido. Quita su contraseña antes de volver a "
            "protegerlo."
        ) from exc
    except pikepdf.PdfError as exc:
        raise PdfToolsError(f"No se pudo proteger el PDF: {exc}") from exc
    return out_path


def unprotect_pdf(
    input: str | Path,
    output: str | Path,
    password: str = "",
) -> Path:
    """Guarda una copia sin cifrado del PDF (requiere la contraseña)."""
    source = Path(input)
    if not source.is_file():
        raise PdfToolsError(f"No existe el archivo: {source}")
    out_path = _pdf_path(output)

    try:
        with pikepdf.open(
            source,
            password=password or "",
            allow_overwriting_input=True,
        ) as pdf:
            if not pdf.is_encrypted:
                raise PdfToolsError("El PDF no está protegido con contraseña.")
            pdf.save(out_path)
    except pikepdf.PasswordError as exc:
        raise PdfToolsError(
            "Contraseña incorrecta o PDF protegido con otra contraseña."
        ) from exc
    except pikepdf.PdfError as exc:
        raise PdfToolsError(f"No se pudo desproteger el PDF: {exc}") from exc
    return out_path


def _pdf_path(output: str | Path) -> Path:
    out_path = Path(output)
    if out_path.suffix.lower() != ".pdf":
        out_path = out_path.with_suffix(".pdf")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    return out_path
