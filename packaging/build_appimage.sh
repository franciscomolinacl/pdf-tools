#!/usr/bin/env bash
# Construye un AppImage portable de PDF Tools para Linux x86_64.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

SKIP_BUILD=0
if [[ "${1:-}" == "--no-build" ]]; then
  SKIP_BUILD=1
fi

VERSION="$(python3 -c 'import pdftools; print(pdftools.__version__)')"
ARCH="$(uname -m)"
APPDIR="$ROOT/build/AppDir"
RELEASE="$ROOT/release"
OUTPUT="$RELEASE/PDFTools-${VERSION}-${ARCH}.AppImage"
TOOLS_DIR="$ROOT/packaging/tools"
APPIMAGETOOL="$TOOLS_DIR/appimagetool-${ARCH}.AppImage"
URL="https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-${ARCH}.AppImage"
DIST_DIR="${DIST_DIR:-$ROOT/dist/PDFTools}"

if [[ "$SKIP_BUILD" -eq 0 ]]; then
  echo "==> Compilando con PyInstaller"
  rm -rf "$ROOT/build/PDFTools" "$ROOT/dist/PDFTools"
  python3 -m PyInstaller --noconfirm --clean packaging/PDFTools.spec
fi

if [[ ! -x "$DIST_DIR/PDFTools" ]]; then
  echo "ERROR: no existe $DIST_DIR/PDFTools. Ejecuta sin --no-build." >&2
  exit 1
fi

echo "==> Usando bundle: $DIST_DIR"

echo "==> Preparando AppDir"
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin" \
         "$APPDIR/usr/share/applications" \
         "$APPDIR/usr/share/icons/hicolor/512x512/apps" \
         "$APPDIR/usr/share/doc/pdftools"

cp -a "$DIST_DIR/." "$APPDIR/usr/bin/"
cp "$ROOT/packaging/AppRun" "$APPDIR/AppRun"
cp "$ROOT/packaging/pdftools.desktop" "$APPDIR/pdftools.desktop"
cp "$ROOT/packaging/pdftools.desktop" "$APPDIR/usr/share/applications/"
cp "$ROOT/packaging/pdftools.png" "$APPDIR/pdftools.png"
cp "$ROOT/packaging/pdftools.png" "$APPDIR/usr/share/icons/hicolor/512x512/apps/"
cp "$ROOT/README.md" "$ROOT/LICENSE" "$ROOT/THIRD_PARTY_LICENSES.md" \
   "$APPDIR/usr/share/doc/pdftools/"
mkdir -p "$APPDIR/usr/share/doc/pdftools/licenses"
cp "$ROOT/licenses/"*.txt "$APPDIR/usr/share/doc/pdftools/licenses/"
chmod +x "$APPDIR/AppRun" "$APPDIR/usr/bin/PDFTools"
ln -sf pdftools.png "$APPDIR/.DirIcon"

mkdir -p "$TOOLS_DIR"
if [[ ! -x "$APPIMAGETOOL" ]]; then
  echo "==> Descargando appimagetool"
  curl -fL --retry 3 -o "$APPIMAGETOOL" "$URL"
  chmod +x "$APPIMAGETOOL"
fi

mkdir -p "$RELEASE"
echo "==> Generando $OUTPUT"
# --appimage-extract-and-run evita depender de FUSE en el equipo de build.
ARCH="$ARCH" "$APPIMAGETOOL" --appimage-extract-and-run --no-appstream \
  "$APPDIR" "$OUTPUT"

echo "==> Listo: $OUTPUT ($(du -h "$OUTPUT" | cut -f1))"

echo "==> Generando SHA256SUMS"
(cd "$RELEASE" && sha256sum "$(basename "$OUTPUT")" > SHA256SUMS)
cat "$RELEASE/SHA256SUMS"
