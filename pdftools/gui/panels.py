"""Paneles de la interfaz, uno por herramienta del catálogo."""

from __future__ import annotations

import json

from PySide6.QtWidgets import (
    QComboBox,
    QLineEdit,
    QPlainTextEdit,
    QSpinBox,
)

from ..core.operations import (
    extract_pages,
    get_metadata,
    images_to_pdf,
    merge_pdfs,
    pdf_to_images,
    reorder_pages,
    rotate_pages,
    split_pdf,
)
from .widgets import (
    IMAGE_FILTER,
    PDF_FILTER,
    FileListEditor,
    PathPicker,
    ToolPanel,
)


class MergePanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Unir PDFs",
            "Combina varios PDFs en un único archivo. Usa Subir/Bajar para "
            "definir el orden final.",
        )
        self.files = FileListEditor(PDF_FILTER)
        self.form.addRow("Archivos:", self.files)
        self.output = PathPicker("save")
        self.form.addRow("Guardar como:", self.output)

    def build_job(self):
        files = self.files.paths()
        if len(files) < 2:
            raise ValueError("Añade al menos dos PDFs.")
        output = self.output.path()
        if not output:
            raise ValueError("Indica el archivo de salida.")
        return lambda: merge_pdfs(files, output)


class SplitPanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Dividir PDF",
            "Separa un PDF en varios archivos: una página por archivo, bloques "
            "de N páginas o tramos concretos.",
        )
        self.input = PathPicker("open")
        self.output_dir = PathPicker("dir")
        self.form.addRow("PDF de entrada:", self.input)
        self.form.addRow("Carpeta de salida:", self.output_dir)

        self.mode = QComboBox()
        self.mode.addItem("Una página por archivo", "each")
        self.mode.addItem("Bloques de N páginas", "every")
        self.mode.addItem("Por rangos", "ranges")
        self.form.addRow("Modo:", self.mode)

        self.every = QSpinBox()
        self.every.setRange(1, 10000)
        self.every.setValue(2)
        self.form.addRow("Páginas por bloque:", self.every)

        self.ranges = QLineEdit()
        self.ranges.setPlaceholderText("Ej.: 1-3, 4-6, 7  (cada tramo = un archivo)")
        self.form.addRow("Rangos:", self.ranges)

        self.mode.currentIndexChanged.connect(self._sync)
        self._sync()

    def _sync(self) -> None:
        mode = self.mode.currentData()
        self.every.setEnabled(mode == "every")
        self.ranges.setEnabled(mode == "ranges")

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF de entrada.")
        output_dir = self.output_dir.path()
        if not output_dir:
            raise ValueError("Selecciona la carpeta de salida.")

        mode = self.mode.currentData()
        every = self.every.value() if mode == "every" else None
        ranges = None
        if mode == "ranges":
            ranges = [
                chunk.strip()
                for chunk in self.ranges.text().split(",")
                if chunk.strip()
            ]
            if not ranges:
                raise ValueError("Escribe al menos un rango (ej.: 1-3).")

        return lambda: split_pdf(
            source, output_dir, mode=mode, every=every, ranges=ranges
        )


class ExtractPanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Extraer páginas",
            "Crea un PDF nuevo solo con las páginas indicadas, en ese mismo orden.",
        )
        self.input = PathPicker("open")
        self.output = PathPicker("save")
        self.pages = QLineEdit("1")
        self.pages.setPlaceholderText("Ej.: 1-3,5")
        self.form.addRow("PDF de entrada:", self.input)
        self.form.addRow("Páginas:", self.pages)
        self.form.addRow("Guardar como:", self.output)

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF de entrada.")
        output = self.output.path()
        if not output:
            raise ValueError("Indica el archivo de salida.")
        if not self.pages.text().strip():
            raise ValueError("Indica las páginas a extraer.")
        pages = self.pages.text()
        return lambda: extract_pages(source, output, pages)


class ReorderPanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Reordenar páginas",
            "Escribe el nuevo orden usando números de página separados por comas.",
        )
        self.input = PathPicker("open")
        self.output = PathPicker("save")
        self.order = QLineEdit()
        self.order.setPlaceholderText("Ej.: 3,1,2,4")
        self.form.addRow("PDF de entrada:", self.input)
        self.form.addRow("Nuevo orden:", self.order)
        self.form.addRow("Guardar como:", self.output)

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF de entrada.")
        output = self.output.path()
        if not output:
            raise ValueError("Indica el archivo de salida.")
        order = self.order.text().strip()
        if not order:
            raise ValueError("Indica el nuevo orden (ej.: 3,1,2).")
        return lambda: reorder_pages(source, output, order)


class RotatePanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Rotar páginas",
            "Gira páginas en sentido horario. Puedes rotar todas o indicar "
            "solo algunas.",
        )
        self.input = PathPicker("open")
        self.output = PathPicker("save")
        self.pages = QLineEdit("all")
        self.pages.setPlaceholderText("all o 1-3,5")
        self.degrees = QComboBox()
        for label, value in (("90° (horario)", 90), ("180°", 180), ("270°", 270)):
            self.degrees.addItem(label, value)
        self.form.addRow("PDF de entrada:", self.input)
        self.form.addRow("Páginas:", self.pages)
        self.form.addRow("Rotación:", self.degrees)
        self.form.addRow("Guardar como:", self.output)

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF de entrada.")
        output = self.output.path()
        if not output:
            raise ValueError("Indica el archivo de salida.")
        pages = self.pages.text().strip() or "all"
        degrees = int(self.degrees.currentData())
        return lambda: rotate_pages(source, output, pages, degrees)


class ImagesToPdfPanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Imágenes a PDF",
            "Convierte imágenes en un PDF. Añádelas en orden y reordénalas con "
            "los botones.",
        )
        self.files = FileListEditor(IMAGE_FILTER)
        self.form.addRow("Imágenes:", self.files)
        self.output = PathPicker("save")
        self.form.addRow("Guardar como:", self.output)

    def build_job(self):
        files = self.files.paths()
        if not files:
            raise ValueError("Añade al menos una imagen.")
        output = self.output.path()
        if not output:
            raise ValueError("Indica el archivo de salida.")
        return lambda: images_to_pdf(files, output)


class PdfToImagesPanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "PDF a imágenes",
            "Exporta cada página como PNG o JPG con la resolución que elijas.",
        )
        self.input = PathPicker("open")
        self.output_dir = PathPicker("dir")
        self.dpi = QSpinBox()
        self.dpi.setRange(36, 1200)
        self.dpi.setValue(150)
        self.dpi.setSuffix(" dpi")
        self.image_format = QComboBox()
        self.image_format.addItem("PNG", "png")
        self.image_format.addItem("JPG", "jpg")
        self.pages = QLineEdit("all")
        self.pages.setPlaceholderText("all o 1-3,5")

        self.form.addRow("PDF de entrada:", self.input)
        self.form.addRow("Carpeta de salida:", self.output_dir)
        self.form.addRow("Resolución:", self.dpi)
        self.form.addRow("Formato:", self.image_format)
        self.form.addRow("Páginas:", self.pages)

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF de entrada.")
        output_dir = self.output_dir.path()
        if not output_dir:
            raise ValueError("Selecciona la carpeta de salida.")
        dpi = self.dpi.value()
        image_format = self.image_format.currentData()
        pages = self.pages.text().strip() or "all"
        return lambda: pdf_to_images(
            source, output_dir, dpi=dpi, image_format=image_format, pages=pages
        )


class MetadataPanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Metadatos",
            "Consulta el título, autor, asunto y fechas del documento.",
        )
        self.input = PathPicker("open")
        self.form.addRow("PDF:", self.input)
        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        self.text.setMinimumHeight(180)
        self.form.addRow("Resultado:", self.text)

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF.")
        return lambda: get_metadata(source)

    def present_result(self, result: object) -> None:
        data = result if isinstance(result, dict) else {}
        self.text.setPlainText(
            json.dumps(data, ensure_ascii=False, indent=2) if data else "(sin metadatos)"
        )
        self.status.setStyleSheet("color: #137333;")
        self.status.setText("Metadatos leídos.")
