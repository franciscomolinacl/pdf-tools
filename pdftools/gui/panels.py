"""Paneles de la interfaz, uno por herramienta del catálogo."""

from __future__ import annotations

import json

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
)

from ..core.operations import (
    PAGE_NUMBER_POSITIONS,
    add_page_numbers,
    add_watermark,
    compress_pdf,
    extract_pages,
    get_metadata,
    images_to_pdf,
    merge_pdfs,
    pdf_to_images,
    protect_pdf,
    reorder_pages,
    rotate_pages,
    set_metadata,
    split_pdf,
    unprotect_pdf,
)
from .widgets import (
    IMAGE_FILTER,
    PDF_FILTER,
    FileListEditor,
    PathPicker,
    ToolPanel,
)

_POSITION_LABELS = {
    "bottom-left": "Abajo a la izquierda",
    "bottom-center": "Abajo centrado",
    "bottom-right": "Abajo a la derecha",
    "top-left": "Arriba a la izquierda",
    "top-center": "Arriba centrado",
    "top-right": "Arriba a la derecha",
}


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


class WatermarkPanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Marca de agua",
            "Superpone un texto semitransparente sobre todas las páginas o "
            "solo algunas. Útil para marcar borradores o copias.",
        )
        self.input = PathPicker("open")
        self.output = PathPicker("save")
        self.text = QLineEdit()
        self.text.setPlaceholderText("Ej.: BORRADOR")
        self.pages = QLineEdit("all")
        self.pages.setPlaceholderText("all o 1-3,5")

        self.opacity = QDoubleSpinBox()
        self.opacity.setRange(0.01, 1.0)
        self.opacity.setSingleStep(0.05)
        self.opacity.setDecimals(2)
        self.opacity.setValue(0.15)

        self.angle = QDoubleSpinBox()
        self.angle.setRange(-180.0, 180.0)
        self.angle.setSingleStep(15.0)
        self.angle.setDecimals(0)
        self.angle.setValue(45.0)
        self.angle.setSuffix("°")

        self.font_size = QSpinBox()
        self.font_size.setRange(0, 400)
        self.font_size.setValue(0)
        self.font_size.setSpecialValueText("Automático")
        self.font_size.setSuffix(" pt")

        self.form.addRow("PDF de entrada:", self.input)
        self.form.addRow("Texto:", self.text)
        self.form.addRow("Páginas:", self.pages)
        self.form.addRow("Opacidad:", self.opacity)
        self.form.addRow("Ángulo:", self.angle)
        self.form.addRow("Tamaño:", self.font_size)
        self.form.addRow("Guardar como:", self.output)

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF de entrada.")
        output = self.output.path()
        if not output:
            raise ValueError("Indica el archivo de salida.")
        text = self.text.text().strip()
        if not text:
            raise ValueError("Escribe el texto de la marca de agua.")
        pages = self.pages.text().strip() or "all"
        opacity = self.opacity.value()
        angle = self.angle.value()
        font_size = self.font_size.value() or None
        return lambda: add_watermark(
            source,
            output,
            text,
            pages=pages,
            opacity=opacity,
            angle=angle,
            font_size=font_size,
        )


class PageNumbersPanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Numerar páginas",
            "Añade «Página N de M» en la posición que elijas. Puedes empezar "
            "a contar desde otro número.",
        )
        self.input = PathPicker("open")
        self.output = PathPicker("save")
        self.pages = QLineEdit("all")
        self.pages.setPlaceholderText("all o 1-3,5")

        self.position = QComboBox()
        for value in PAGE_NUMBER_POSITIONS:
            self.position.addItem(_POSITION_LABELS[value], value)

        self.start = QSpinBox()
        self.start.setRange(0, 100000)
        self.start.setValue(1)

        self.font_size = QSpinBox()
        self.font_size.setRange(4, 200)
        self.font_size.setValue(10)
        self.font_size.setSuffix(" pt")

        self.form.addRow("PDF de entrada:", self.input)
        self.form.addRow("Páginas:", self.pages)
        self.form.addRow("Posición:", self.position)
        self.form.addRow("Empezar en:", self.start)
        self.form.addRow("Tamaño:", self.font_size)
        self.form.addRow("Guardar como:", self.output)

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF de entrada.")
        output = self.output.path()
        if not output:
            raise ValueError("Indica el archivo de salida.")
        pages = self.pages.text().strip() or "all"
        position = self.position.currentData()
        start = self.start.value()
        font_size = float(self.font_size.value())
        return lambda: add_page_numbers(
            source,
            output,
            pages=pages,
            position=position,
            start=start,
            font_size=font_size,
        )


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


class CompressPanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Comprimir PDF",
            "Reduce el tamaño del archivo. El modo sin pérdida recomprime "
            "datos internos; el modo raster convierte cada página en imagen.",
        )
        self.input = PathPicker("open")
        self.output = PathPicker("save")

        self.mode = QComboBox()
        self.mode.addItem("Sin pérdida (mantiene el texto)", "lossless")
        self.mode.addItem("Rasterizar páginas (máxima reducción)", "raster")

        self.dpi = QSpinBox()
        self.dpi.setRange(36, 600)
        self.dpi.setValue(150)
        self.dpi.setSuffix(" dpi")

        self.quality = QSpinBox()
        self.quality.setRange(1, 95)
        self.quality.setValue(80)
        self.quality.setSuffix(" %")

        self.form.addRow("PDF de entrada:", self.input)
        self.form.addRow("Modo:", self.mode)
        self.form.addRow("Resolución:", self.dpi)
        self.form.addRow("Calidad JPEG:", self.quality)
        self.form.addRow("Guardar como:", self.output)

        self.mode.currentIndexChanged.connect(self._sync)
        self._sync()

    def _sync(self) -> None:
        raster = self.mode.currentData() == "raster"
        self.dpi.setEnabled(raster)
        self.quality.setEnabled(raster)

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF de entrada.")
        output = self.output.path()
        if not output:
            raise ValueError("Indica el archivo de salida.")
        mode = self.mode.currentData()
        dpi = self.dpi.value()
        quality = self.quality.value()
        return lambda: compress_pdf(
            source, output, mode=mode, dpi=dpi, quality=quality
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


class EditMetadataPanel(ToolPanel):
    _FIELDS = (
        ("title", "Título:"),
        ("author", "Autor:"),
        ("subject", "Asunto:"),
        ("creator", "Creador:"),
        ("keywords", "Palabras clave:"),
        ("producer", "Productor:"),
    )

    def __init__(self) -> None:
        super().__init__(
            "Editar metadatos",
            "Cambia el título, autor, asunto o palabras clave del documento. "
            "Los campos vacíos mantienen el valor actual.",
        )
        self.input = PathPicker("open")
        self.output = PathPicker("save")
        self.form.addRow("PDF de entrada:", self.input)

        load_button = QPushButton("Cargar metadatos actuales")
        load_button.clicked.connect(self._load_current)
        self.form.addRow("", load_button)

        self.fields: dict[str, QLineEdit] = {}
        for key, label in self._FIELDS:
            field = QLineEdit()
            self.fields[key] = field
            self.form.addRow(label, field)

        self.form.addRow("Guardar como:", self.output)

    def _load_current(self) -> None:
        source = self.input.path()
        if not source:
            self._show_error("Selecciona primero el PDF de entrada.")
            return
        try:
            metadata = get_metadata(source)
        except Exception as exc:  # noqa: BLE001 - se muestra en la UI
            self._show_error(str(exc))
            return

        labels = {
            "title": "Título",
            "author": "Autor",
            "subject": "Asunto",
            "creator": "Creador",
            "keywords": "Palabras clave",
            "producer": "Productor",
        }
        for key, label in labels.items():
            self.fields[key].setText(metadata.get(label, ""))

        self.status.setStyleSheet("color: #137333;")
        self.status.setText("Metadatos cargados.")

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF de entrada.")
        output = self.output.path()
        if not output:
            raise ValueError("Indica el archivo de salida.")

        values = {
            key: field.text().strip() or None
            for key, field in self.fields.items()
        }
        if all(value is None for value in values.values()):
            raise ValueError("Escribe al menos un metadato para cambiar.")
        return lambda: set_metadata(source, output, **values)


class ProtectPanel(ToolPanel):
    def __init__(self) -> None:
        super().__init__(
            "Proteger PDF",
            "Añade una contraseña AES-256 para abrir el documento o quita la "
            "protección de un PDF del que conozcas la contraseña.",
        )
        self.input = PathPicker("open")
        self.output = PathPicker("save")

        self.mode = QComboBox()
        self.mode.addItem("Proteger con contraseña", "protect")
        self.mode.addItem("Quitar la contraseña", "unprotect")

        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText("Contraseña de apertura")

        self.owner_password = QLineEdit()
        self.owner_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.owner_password.setPlaceholderText("Opcional: contraseña de propietario")

        self.allow_printing = QCheckBox("Permitir imprimir")
        self.allow_printing.setChecked(True)
        self.allow_copying = QCheckBox("Permitir copiar texto")
        self.allow_copying.setChecked(True)

        self.form.addRow("PDF de entrada:", self.input)
        self.form.addRow("Acción:", self.mode)
        self.form.addRow("Contraseña:", self.password)
        self.form.addRow("Propietario:", self.owner_password)
        self.form.addRow("", self.allow_printing)
        self.form.addRow("", self.allow_copying)
        self.form.addRow("Guardar como:", self.output)

        self.mode.currentIndexChanged.connect(self._sync)
        self._sync()

    def _sync(self) -> None:
        protecting = self.mode.currentData() == "protect"
        self.owner_password.setEnabled(protecting)
        self.allow_printing.setEnabled(protecting)
        self.allow_copying.setEnabled(protecting)
        self.password.setPlaceholderText(
            "Contraseña de apertura"
            if protecting
            else "Contraseña actual (vacío si solo tiene restricciones)"
        )

    def build_job(self):
        source = self.input.path()
        if not source:
            raise ValueError("Selecciona el PDF de entrada.")
        output = self.output.path()
        if not output:
            raise ValueError("Indica el archivo de salida.")

        action = self.mode.currentData()
        password = self.password.text()
        if action == "protect":
            if not password:
                raise ValueError("Indica una contraseña para proteger el PDF.")
            owner = self.owner_password.text() or None
            allow_printing = self.allow_printing.isChecked()
            allow_copying = self.allow_copying.isChecked()
            return lambda: protect_pdf(
                source,
                output,
                password,
                owner_password=owner,
                allow_printing=allow_printing,
                allow_copying=allow_copying,
            )
        return lambda: unprotect_pdf(source, output, password)
