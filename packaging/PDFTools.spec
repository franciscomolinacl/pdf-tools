# -*- mode: python ; coding: utf-8 -*-
"""Spec de PyInstaller para un bundle Linux ligero y portable."""

from pathlib import Path

from PyInstaller.utils.hooks import collect_all

SPEC_DIR = Path(SPECPATH)
ICON = SPEC_DIR / "pdftools.png"

datas = [(str(ICON), "pdftools/gui/assets")]
binaries = []
hiddenimports = []

# pypdfium2 no tiene hook propio: hay que recolectar su binario (pdfium).
d, b, h = collect_all("pypdfium2")
datas += d
binaries += b
hiddenimports += h

# img2pdf importa tkinter para su GUI opcional, que no usamos.
excludes = ["tkinter", "_tkinter", "tcl", "tk"]

a = Analysis(
    [str(SPEC_DIR.parent / "packaging" / "launcher.py")],
    pathex=[str(SPEC_DIR.parent)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)

# Plugins de Qt y datos que no aportan nada a esta app.
_MARKERS = (
    "/translations/",
    "/plugins/platformthemes/",   # temas GTK/KDE (arrastran GTK, KF6…)
    "/plugins/iconengines/",      # iconos SVG (no usamos)
    "/plugins/imageformats/",     # formatos de imagen extra y sus codecs
    "/plugins/generic/",
    "/plugins/networkinformation/",
    "/plugins/tls/",
    "/qml/",
)

# Bibliotecas que solo entraban por esos plugins.
_LIB_PREFIXES = (
    "libkf6",
    "libgtk-3",
    "libgdk-3",
    "libgdk_pixbuf",
    "libglycin",
    "libpango",
    "libjavascriptcoregtk",
    "libwebkit2gtk",
    "libjxl",
    "libheif",
    "libaom",
    "libsvtav1enc",
    "librav1e",
    "libdav1d",
    "libde265",
    "libx265",
    "libx264",
    "libtcl",
    "libtk",
    "libqt6pdf",
    "libqt6quick",
    "libqt6qml",
)


def _norm(value: str) -> str:
    return value.replace("\\", "/").lower()


def _is_plugin_or_data(entry) -> bool:
    return any(marker in _norm(entry[0]) for marker in _MARKERS)


def _is_unused_binary(entry) -> bool:
    for candidate in entry[:2]:
        name = _norm(candidate)
        if any(marker in name for marker in _MARKERS):
            return True
        base = name.rsplit("/", 1)[-1]
        if base.startswith(_LIB_PREFIXES):
            return True
    return False


a.datas = [entry for entry in a.datas if not _is_plugin_or_data(entry)]
a.binaries = [entry for entry in a.binaries if not _is_unused_binary(entry)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PDFTools",
    debug=False,
    bootloader_ignore_signals=False,
    strip=True,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ICON),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=True,
    upx=False,
    upx_exclude=[],
    name="PDFTools",
)
