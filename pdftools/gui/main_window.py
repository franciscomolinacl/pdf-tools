"""Ventana principal: catálogo de herramientas + panel activo."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QSplitter,
    QStackedWidget,
)

from ..core.registry import TOOLS
from .panels import (
    CompressPanel,
    EditMetadataPanel,
    ExtractPanel,
    ImagesToPdfPanel,
    MergePanel,
    MetadataPanel,
    PageNumbersPanel,
    PdfToImagesPanel,
    ProtectPanel,
    ReorderPanel,
    RotatePanel,
    SplitPanel,
    WatermarkPanel,
)


def _create_panels() -> dict[str, "object"]:
    return {
        "merge": MergePanel(),
        "split": SplitPanel(),
        "extract": ExtractPanel(),
        "reorder": ReorderPanel(),
        "rotate": RotatePanel(),
        "watermark": WatermarkPanel(),
        "page_numbers": PageNumbersPanel(),
        "images_to_pdf": ImagesToPdfPanel(),
        "pdf_to_images": PdfToImagesPanel(),
        "compress": CompressPanel(),
        "protect": ProtectPanel(),
        "metadata": MetadataPanel(),
        "edit_metadata": EditMetadataPanel(),
    }


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("PDF Tools")
        self.resize(1000, 700)

        self.tool_list = QListWidget()
        self.tool_list.setMinimumWidth(220)
        self.tool_list.setMaximumWidth(320)

        self.stack = QStackedWidget()
        self._descriptions: list[str] = []

        panels = _create_panels()
        for tool in TOOLS:
            item = QListWidgetItem(tool.label)
            item.setToolTip(tool.description)
            self.tool_list.addItem(item)
            self.stack.addWidget(panels[tool.id])
            self._descriptions.append(tool.description)

        self.tool_list.currentRowChanged.connect(self._on_tool_changed)
        self.tool_list.setCurrentRow(0)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.tool_list)
        splitter.addWidget(self.stack)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([240, 760])
        self.setCentralWidget(splitter)

        self.statusBar().showMessage("Selecciona una herramienta para empezar.")

    def _on_tool_changed(self, row: int) -> None:
        self.stack.setCurrentIndex(row)
        if 0 <= row < len(self._descriptions):
            self.statusBar().showMessage(self._descriptions[row])
