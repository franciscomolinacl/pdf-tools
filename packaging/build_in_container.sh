#!/usr/bin/env bash
# Compila el bundle con Ubuntu 22.04 (glibc 2.35) para máxima portabilidad.
# Requiere podman o docker; los archivos se generan en dist-ubuntu/.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="${BUILD_IMAGE:-ubuntu:22.04}"

if command -v podman >/dev/null 2>&1; then
  ENGINE="podman"
elif command -v docker >/dev/null 2>&1; then
  ENGINE="docker"
else
  echo "ERROR: se necesita podman o docker." >&2
  exit 1
fi

echo "==> Compilando en $IMAGE con $ENGINE"
"$ENGINE" run --rm --network=host -v "$ROOT:/src:Z" -w /src "$IMAGE" bash -c '
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -qq
# libpython3.10 y binutils (objdump/strip) son necesarios para PyInstaller.
apt-get install -y -qq --no-install-recommends \
  python3 python3-venv python3-pip libpython3.10 binutils \
  libgl1 libegl1 libxkbcommon0 libxkbcommon-x11-0 libfontconfig1 libfreetype6 \
  libx11-6 libx11-xcb1 libxcb1 libxcb-icccm4 libxcb-image0 \
  libxcb-keysyms1 libxcb-render-util0 libxcb-shape0 libxcb-xinerama0 libxcb-xkb1 \
  libxcb-cursor0 libglib2.0-0 >/dev/null

python3 -m venv /opt/venv
/opt/venv/bin/pip install -q --upgrade pip
/opt/venv/bin/pip install -q \
  "pypdf>=4" "pypdfium2>=4" "img2pdf>=0.5" "Pillow>=10" "PySide6>=6.6" \
  "pikepdf>=8" pyinstaller

cd /src
rm -rf build-ubuntu dist-ubuntu
/opt/venv/bin/pyinstaller --noconfirm --clean \
  --distpath /src/dist-ubuntu \
  --workpath /src/build-ubuntu \
  /src/packaging/PDFTools.spec

echo "==> Versiones empaquetadas"
/opt/venv/bin/python - <<'"'"'PY'"'"'
import importlib.metadata as md
for name in ("PySide6", "pypdf", "pypdfium2", "img2pdf", "pikepdf", "lxml", "Pillow", "pyinstaller"):
    try:
        print(f"{name}=={md.version(name)}")
    except md.PackageNotFoundError:
        pass
PY
echo "==> glibc del build: $(ldd --version | head -1)"
'

echo "==> Bundle generado: $ROOT/dist-ubuntu/PDFTools"
du -sh "$ROOT/dist-ubuntu/PDFTools"
echo
echo "Para generar el AppImage:"
echo "  DIST_DIR=\"$ROOT/dist-ubuntu/PDFTools\" \"$ROOT/packaging/build_appimage.sh\" --no-build"
