"""Widgets reutilizables de la interfaz Qt."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

PDF_FILTER = "Archivos PDF (*.pdf)"
IMAGE_FILTER = "Imágenes (*.png *.jpg *.jpeg *.tif *.tiff *.bmp *.webp *.gif)"


class WorkerSignals(QObject):
    finished = Signal(object)
    failed = Signal(str)


class Worker(QRunnable):
    """Ejecuta una función en segundo plano y emite el resultado."""

    def __init__(self, fn: Callable[[], object]) -> None:
        super().__init__()
        self._fn = fn
        self.signals = WorkerSignals()

    def run(self) -> None:  # noqa: D401 - API de Qt
        try:
            result = self._fn()
        except Exception as exc:  # noqa: BLE001 - se muestra en la UI
            self.signals.failed.emit(str(exc))
        else:
            self.signals.finished.emit(result)


class PathPicker(QWidget):
    """Campo de texto con botón para elegir archivo o carpeta."""

    def __init__(
        self,
        mode: str = "open",
        file_filter: str = PDF_FILTER,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._mode = mode
        self._filter = file_filter

        self.edit = QLineEdit()
        self.edit.setPlaceholderText(
            {"open": "Selecciona un archivo…", "save": "Archivo de salida…"}.get(
                mode, "Selecciona una carpeta…"
            )
        )
        button = QPushButton("Examinar…")
        button.clicked.connect(self._browse)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.edit, 1)
        layout.addWidget(button)

    def _browse(self) -> None:
        if self._mode == "dir":
            chosen = QFileDialog.getExistingDirectory(self, "Selecciona una carpeta")
        elif self._mode == "save":
            chosen, _ = QFileDialog.getSaveFileName(
                self, "Guardar como", "", self._filter
            )
        else:
            chosen, _ = QFileDialog.getOpenFileName(
                self, "Selecciona un archivo", "", self._filter
            )
        if chosen:
            self.edit.setText(chosen)

    def path(self) -> str:
        return self.edit.text().strip()

    def set_path(self, value: str | Path) -> None:
        self.edit.setText(str(value))


class FileListEditor(QWidget):
    """Lista de archivos con botones para añadir, quitar y reordenar."""

    def __init__(self, file_filter: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._filter = file_filter
        self.list = QListWidget()
        self.list.setMinimumHeight(130)

        row = QHBoxLayout()
        for label, slot in (
            ("Añadir…", self._add),
            ("Quitar", self._remove),
            ("Subir", lambda: self._move(-1)),
            ("Bajar", lambda: self._move(1)),
        ):
            button = QPushButton(label)
            button.clicked.connect(slot)
            row.addWidget(button)
        row.addStretch(1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.list)
        layout.addLayout(row)

    def _add(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Selecciona archivos", "", self._filter
        )
        for path in paths:
            self.list.addItem(path)

    def _remove(self) -> None:
        row = self.list.currentRow()
        if row >= 0:
            self.list.takeItem(row)

    def _move(self, delta: int) -> None:
        row = self.list.currentRow()
        target = row + delta
        if row < 0 or target < 0 or target >= self.list.count():
            return
        item = self.list.takeItem(row)
        self.list.insertItem(target, item)
        self.list.setCurrentRow(target)

    def paths(self) -> list[str]:
        return [self.list.item(i).text() for i in range(self.list.count())]


class ToolPanel(QWidget):
    """Base de un panel de herramienta: formulario + ejecución en background."""

    def __init__(self, title: str, description: str, parent: QWidget | None = None):
        super().__init__(parent)
        self._pool = QThreadPool.globalInstance()

        heading = QLabel(title)
        heading.setStyleSheet("font-size: 18px; font-weight: 600;")
        subtitle = QLabel(description)
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: #666;")

        self.form = QFormLayout()

        self.run_button = QPushButton("Ejecutar")
        self.run_button.setMinimumHeight(34)
        self.run_button.clicked.connect(self._start)

        self.status = QLabel("")
        self.status.setWordWrap(True)

        outer = QVBoxLayout(self)
        outer.addWidget(heading)
        outer.addWidget(subtitle)
        outer.addSpacing(8)
        outer.addLayout(self.form)
        outer.addSpacing(8)
        outer.addWidget(self.run_button)
        outer.addWidget(self.status)
        outer.addStretch(1)

    # -- API para las subclases -------------------------------------------
    def build_job(self) -> Callable[[], object]:
        raise NotImplementedError

    def present_result(self, result: object) -> None:
        self.status.setStyleSheet("color: #137333;")
        self.status.setText(format_result(result))

    # -- Interno -----------------------------------------------------------
    def _start(self) -> None:
        try:
            job = self.build_job()
        except Exception as exc:  # noqa: BLE001 - validación de formulario
            self._show_error(str(exc))
            return

        self.run_button.setEnabled(False)
        self.status.setStyleSheet("color: #555;")
        self.status.setText("Procesando…")

        worker = Worker(job)
        worker.signals.finished.connect(self._on_finished)
        worker.signals.failed.connect(self._on_failed)
        self._pool.start(worker)

    def _on_finished(self, result: object) -> None:
        self.run_button.setEnabled(True)
        self.present_result(result)

    def _on_failed(self, message: str) -> None:
        self.run_button.setEnabled(True)
        self._show_error(message)

    def _show_error(self, message: str) -> None:
        self.status.setStyleSheet("color: #b00020;")
        self.status.setText(f"Error: {message}")


def format_result(result: object) -> str:
    if isinstance(result, list):
        if not result:
            return "No se generó ningún archivo."
        listing = "\n".join(f"• {item}" for item in result)
        return f"Hecho ({len(result)} archivo/s):\n{listing}"
    if isinstance(result, Path):
        return f"Hecho: {result}"
    return f"Hecho: {result}"
