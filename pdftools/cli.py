"""Interfaz de línea de comandos de PDF Tools."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core.errors import PdfToolsError
from .core.operations import (
    extract_pages,
    get_metadata,
    images_to_pdf,
    merge_pdfs,
    pdf_to_images,
    reorder_pages,
    rotate_pages,
    set_metadata,
    split_pdf,
)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdftools",
        description="Herramientas PDF de escritorio (estilo ilovepdf).",
    )
    parser.add_argument("--version", action="version", version=f"pdftools {__version__}")
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMANDO")

    # merge
    p = sub.add_parser("merge", help="Unir varios PDFs en uno.")
    p.add_argument("inputs", nargs="+", help="PDFs de entrada, en orden.")
    p.add_argument("-o", "--output", required=True, help="PDF de salida.")

    # split
    p = sub.add_parser("split", help="Dividir un PDF en varios archivos.")
    p.add_argument("input", help="PDF de entrada.")
    p.add_argument("-o", "--output", required=True, help="Carpeta de salida.")
    p.add_argument(
        "--mode",
        choices=("each", "every", "ranges"),
        default="each",
        help="Criterio de división (por defecto: each).",
    )
    p.add_argument("--every", type=int, help="Páginas por archivo (modo every).")
    p.add_argument(
        "--ranges",
        action="append",
        help="Rango por archivo, p. ej. 1-3. Se puede repetir.",
    )

    # extract
    p = sub.add_parser("extract", help="Extraer páginas concretas.")
    p.add_argument("input", help="PDF de entrada.")
    p.add_argument("-o", "--output", required=True, help="PDF de salida.")
    p.add_argument("--pages", required=True, help="Páginas, p. ej. 1-3,5.")

    # reorder
    p = sub.add_parser("reorder", help="Reordenar las páginas.")
    p.add_argument("input", help="PDF de entrada.")
    p.add_argument("-o", "--output", required=True, help="PDF de salida.")
    p.add_argument("--order", required=True, help="Nuevo orden, p. ej. 3,1,2.")

    # rotate
    p = sub.add_parser("rotate", help="Rotar páginas.")
    p.add_argument("input", help="PDF de entrada.")
    p.add_argument("-o", "--output", required=True, help="PDF de salida.")
    p.add_argument("--pages", default="all", help="Páginas a rotar (defecto: all).")
    p.add_argument(
        "--degrees",
        type=int,
        default=90,
        choices=(90, 180, 270),
        help="Grados en sentido horario (defecto: 90).",
    )

    # images
    p = sub.add_parser("images", help="Convertir imágenes en un PDF.")
    p.add_argument("images", nargs="+", help="Imágenes de entrada, en orden.")
    p.add_argument("-o", "--output", required=True, help="PDF de salida.")

    # pdf2img
    p = sub.add_parser("pdf2img", help="Convertir un PDF en imágenes.")
    p.add_argument("input", help="PDF de entrada.")
    p.add_argument("-o", "--output", required=True, help="Carpeta de salida.")
    p.add_argument("--dpi", type=int, default=150, help="Resolución (defecto: 150).")
    p.add_argument(
        "--format", choices=("png", "jpg"), default="png", help="Formato de imagen."
    )
    p.add_argument("--pages", default="all", help="Páginas (defecto: all).")

    # metadata
    p = sub.add_parser("metadata", help="Mostrar los metadatos del PDF.")
    p.add_argument("input", help="PDF de entrada.")
    p.add_argument("--json", action="store_true", help="Salida en JSON.")

    # set-metadata
    p = sub.add_parser("set-metadata", help="Copiar el PDF con nuevos metadatos.")
    p.add_argument("input", help="PDF de entrada.")
    p.add_argument("-o", "--output", required=True, help="PDF de salida.")
    p.add_argument("--title")
    p.add_argument("--author")
    p.add_argument("--subject")
    p.add_argument("--creator")
    p.add_argument("--keywords")
    p.add_argument("--producer")

    return parser


def _print_paths(result: Path | list[Path]) -> None:
    if isinstance(result, list):
        for path in result:
            print(path)
    else:
        print(result)


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "merge":
            _print_paths(merge_pdfs(args.inputs, args.output))
        elif args.command == "split":
            _print_paths(
                split_pdf(
                    args.input,
                    args.output,
                    mode=args.mode,
                    every=args.every,
                    ranges=args.ranges,
                )
            )
        elif args.command == "extract":
            _print_paths(extract_pages(args.input, args.output, args.pages))
        elif args.command == "reorder":
            _print_paths(reorder_pages(args.input, args.output, args.order))
        elif args.command == "rotate":
            _print_paths(
                rotate_pages(args.input, args.output, args.pages, args.degrees)
            )
        elif args.command == "images":
            _print_paths(images_to_pdf(args.images, args.output))
        elif args.command == "pdf2img":
            _print_paths(
                pdf_to_images(
                    args.input,
                    args.output,
                    dpi=args.dpi,
                    image_format=args.format,
                    pages=args.pages,
                )
            )
        elif args.command == "metadata":
            data = get_metadata(args.input)
            if args.json:
                print(json.dumps(data, ensure_ascii=False, indent=2))
            elif not data:
                print("(sin metadatos)")
            else:
                for label, value in data.items():
                    print(f"{label}: {value}")
        elif args.command == "set-metadata":
            _print_paths(
                set_metadata(
                    args.input,
                    args.output,
                    title=args.title,
                    author=args.author,
                    subject=args.subject,
                    creator=args.creator,
                    keywords=args.keywords,
                    producer=args.producer,
                )
            )
        else:  # pragma: no cover - argparse ya valida
            parser.error(f"Comando desconocido: {args.command}")
    except PdfToolsError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"Error de archivo: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
