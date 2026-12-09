"""Catálogo de herramientas: fuente única para GUI, CLI y documentación."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Tool:
    id: str
    label: str
    description: str
    category: str


TOOLS: tuple[Tool, ...] = (
    Tool(
        "merge",
        "Unir PDFs",
        "Combina varios PDFs en un único archivo, en el orden que elijas.",
        "Organizar",
    ),
    Tool(
        "split",
        "Dividir PDF",
        "Separa un PDF en varios archivos: por página, por bloques o por rangos.",
        "Organizar",
    ),
    Tool(
        "extract",
        "Extraer páginas",
        "Crea un PDF nuevo solo con las páginas que selecciones.",
        "Organizar",
    ),
    Tool(
        "reorder",
        "Reordenar páginas",
        "Cambia el orden de las páginas de un PDF.",
        "Organizar",
    ),
    Tool(
        "rotate",
        "Rotar páginas",
        "Gira 90, 180 o 270 grados todas las páginas o solo algunas.",
        "Editar",
    ),
    Tool(
        "images_to_pdf",
        "Imágenes a PDF",
        "Convierte imágenes PNG, JPG, TIFF… en un PDF.",
        "Convertir",
    ),
    Tool(
        "pdf_to_images",
        "PDF a imágenes",
        "Exporta las páginas del PDF como imágenes PNG o JPG.",
        "Convertir",
    ),
    Tool(
        "metadata",
        "Metadatos",
        "Consulta título, autor y demás información del documento.",
        "Información",
    ),
)
