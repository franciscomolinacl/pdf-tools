# PDF Tools

Herramientas PDF de escritorio, **multiplataforma** (Linux y Windows) y **portables**,
inspiradas en la experiencia de ilovepdf. Interfaz Qt + línea de comandos, sobre un
núcleo de operaciones independiente y testeado.

## Estado actual (V2)

| Herramienta | GUI | CLI |
|---|---|---|
| Unir PDFs | ✅ | `merge` |
| Dividir PDF (página / bloques / rangos) | ✅ | `split` |
| Extraer páginas | ✅ | `extract` |
| Reordenar páginas | ✅ | `reorder` |
| Rotar páginas | ✅ | `rotate` |
| Comprimir PDF (sin pérdida / raster) | ✅ | `compress` |
| Marca de agua | ✅ | `watermark` |
| Numerar páginas | ✅ | `number` |
| Imágenes → PDF | ✅ | `images` |
| PDF → imágenes (PNG/JPG) | ✅ | `pdf2img` |
| Leer metadatos | ✅ | `metadata` |
| Editar metadatos | ✅ | `set-metadata` |
| Proteger / desproteger | ✅ | `protect` / `unprotect` |

La app **no escribe configuración ni caché**: todo lo que genera va donde tú indiques.
Eso la hace portable de facto (puede ejecutarse desde un USB).

## Requisitos

- Python 3.10+
- PySide6 (solo para la GUI)
- pikepdf (para proteger/desproteger; incluye qpdf)

## Instalación para desarrollo

```bash
cd pdf-tools
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e ".[gui,dev]"
```

> En Fedora, si no tienes `pip`: `python3 -m ensurepip --user`.

## Uso

### Interfaz gráfica

```bash
python -m pdftools
# o, tras instalar:
pdftools-gui
```

Elige una herramienta en la barra lateral, rellena el formulario y pulsa **Ejecutar**.
Las operaciones se ejecutan en segundo plano para no bloquear la ventana.

### Línea de comandos

```bash
# Unir
pdftools merge -o unido.pdf a.pdf b.pdf c.pdf

# Dividir: una página por archivo
pdftools split documento.pdf -o salida/ --mode each

# Dividir: bloques de 5 páginas
pdftools split documento.pdf -o salida/ --mode every --every 5

# Dividir: un archivo por tramo
pdftools split documento.pdf -o salida/ --mode ranges --ranges 1-3 --ranges 4-6

# Extraer / reordenar / rotar
pdftools extract documento.pdf -o extracto.pdf --pages 1-3,5
pdftools reorder documento.pdf -o ordenado.pdf --order 3,1,2
pdftools rotate documento.pdf -o rotado.pdf --pages all --degrees 90

# Conversiones
pdftools images -o fotos.pdf foto1.png foto2.jpg
pdftools pdf2img documento.pdf -o imagenes/ --dpi 150 --format png --pages 1-2

# Optimizar
pdftools compress documento.pdf -o ligero.pdf
pdftools compress escaneado.pdf -o ligero.pdf --mode raster --dpi 150 --quality 75

# Marca de agua y numeración
pdftools watermark documento.pdf -o marca.pdf --text "BORRADOR" --opacity 0.2 --angle 45
pdftools number documento.pdf -o numerado.pdf --position bottom-right --start 1

# Seguridad
pdftools protect documento.pdf -o protegido.pdf --password "clave"
pdftools protect documento.pdf -o restringido.pdf --password "clave" --no-copy
pdftools unprotect protegido.pdf -o libre.pdf --password "clave"

# Metadatos
pdftools metadata documento.pdf
pdftools metadata documento.pdf --json
pdftools set-metadata documento.pdf -o meta.pdf --title "Mi documento" --author "Ada"
```

Sintaxis de páginas: `all`, `1`, `1,3,5`, `2-4`, `1-3,7`, rangos abiertos `-3` / `4-`.

## Estructura del proyecto

```
pdf-tools/
├── pdftools/
│   ├── core/
│   │   ├── operations/     # lógica pura (merge, split, transform, convert, markup, optimize, security, metadata)
│   │   ├── pdfio.py        # apertura/escritura segura de PDFs
│   │   ├── pages.py        # parseo de rangos y rotaciones
│   │   └── registry.py     # catálogo de herramientas
│   ├── cli.py              # CLI con argparse
│   └── gui/                # PySide6 (widgets, paneles, ventana)
├── tests/                  # pytest
├── licenses/               # textos de licencias de terceros
├── packaging/
│   ├── PDFTools.spec       # bundle PyInstaller optimizado
│   ├── build_appimage.sh   # ensambla el AppImage
│   ├── build_in_container.sh # build portable en Ubuntu 22.04
│   ├── pdftools.desktop
│   ├── AppRun
│   └── make_icon.py
├── THIRD_PARTY_LICENSES.md
├── CHANGELOG.md
└── pyproject.toml
```

El núcleo no importa Qt: la misma lógica alimenta GUI, CLI y futuros frontends
(por ejemplo, un servidor web local).

## Tests

```bash
python -m pytest
```

## Empaquetado portable

El objetivo es distribuir **sin instalar Python ni dependencias** en la máquina
destino. El paquete generado para Linux es un **AppImage** de un solo archivo.

### AppImage

La build de la V2 genera:

```
release/PDFTools-0.2.0-x86_64.AppImage
```

```bash
cd pdf-tools
chmod +x release/PDFTools-0.2.0-x86_64.AppImage

./release/PDFTools-0.2.0-x86_64.AppImage              # abre la GUI
./release/PDFTools-0.2.0-x86_64.AppImage --cli --help # misma app, modo CLI
```

Si el sistema no tiene FUSE:

```bash
./release/PDFTools-0.2.0-x86_64.AppImage --appimage-extract-and-run
```

> Descarga el AppImage 0.2.0 y su `SHA256SUMS` desde la sección
> [Releases](https://github.com/franciscomolinacl/pdf-tools/releases).

Características del paquete:

- **x86_64**, compilado en Ubuntu 22.04 → requiere **glibc ≥ 2.35**
  (Ubuntu 22.04+, Debian 12+, Fedora 36+, etc.). Probado en Fedora 45 con
  X11 y Wayland.
- Incluye Python 3.10, Qt/PySide6, pdfium, pypdf, img2pdf, pikepdf (con qpdf) y Pillow.
- Incluye los textos de licencia del proyecto y de terceros en
  `usr/share/doc/pdftools/` (también en [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md)).
- No escribe configuración: se puede ejecutar desde un USB.
- Los plugins de Qt no usados (WebEngine, Quick/Qml, temas GTK/KDE, traducciones,
  codecs de imagen extra) se filtran en `packaging/PDFTools.spec`: de ~334 MB a
  ~154 MB sin comprimir (~58 MB de AppImage).
- La build genera `release/SHA256SUMS` para verificar la descarga:
  `sha256sum -c SHA256SUMS`.

Para integrarlo en el menú de aplicaciones: [AppImageLauncher](https://github.com/TheAssassin/AppImageLauncher)
o extraer el AppDir y copiar `pdftools.desktop` + `pdftools.png` a
`~/.local/share/applications` e `~/.local/share/icons`.

### Recompilar el AppImage

Build portable recomendada (contenedor Ubuntu 22.04, glibc 2.35):

```bash
./packaging/build_in_container.sh
DIST_DIR="$PWD/dist-ubuntu/PDFTools" ./packaging/build_appimage.sh --no-build
```

Build nativa (usa la distro actual; solo para probar en esa misma distro):

```bash
./packaging/build_appimage.sh
```

Ambas escriben en `release/PDFTools-<version>-x86_64.AppImage`. El script
descarga `appimagetool` automáticamente en `packaging/tools/`.

### Windows (más adelante)

La misma base sirve, pero hay que generar el ejecutable **en Windows** (no hay
compilación cruzada fiable con Qt):

```bat
python -m pip install pyside6 pypdf pypdfium2 img2pdf pillow pyinstaller
pyinstaller --noconfirm --clean --windowed --onefile --name PDFTools ^
  --collect-all pypdfium2 --collect-all img2pdf ^
  packaging\launcher.py
```

El resultado sería `dist\PDFTools.exe`, con la misma CLI vía `PDFTools.exe --cli`.
A medio plazo conviene firmar el binario para evitar avisos de SmartScreen.

### Notas de portabilidad

- `pypdf` e `img2pdf` son Python puro; `pypdfium2` incluye pdfium y `pikepdf`
  incluye qpdf en sus wheels. La app no necesita Ghostscript ni poppler.
- Si más adelante añades OCR (Tesseract) o compresión con Ghostscript, **empaqueta
  esos binarios** por plataforma en `resources/bin/<os>/` y resuélvelos relativos
  al ejecutable.
- Compila en la distro más antigua que quieras soportar: la versión de glibc del
  sistema de build marca el mínimo del binario.

## Hoja de ruta

1. **MVP (hecho)**: organizar páginas, conversiones básicas, metadatos.
2. **V2 (hecho)**: comprimir, marca de agua, numeración, proteger/desproteger, editar metadatos en GUI.
3. **V3**: OCR, Office ↔ PDF (LibreOffice headless), firma digital (`pyhanko`).
4. **Pulido**: arrastrar y soltar, presets, cola por lotes, historial, i18n.

## Licencia

Este proyecto se distribuye bajo la **GNU General Public License v3.0 o posterior**
(GPL-3.0-or-later). Copyright (C) 2026 Francisco Molina.

Puedes usar, estudiar, modificar y redistribuir el programa libremente; las
versiones derivadas deben mantenerse bajo la misma licencia y conservar la
autoría. El texto completo está en [`LICENSE`](LICENSE).

Dependencias principales y sus licencias:

- **PySide6 / Qt**: LGPL-3.0 (se enlaza dinámicamente y el AppImage permite
  reemplazar las librerías).
- **img2pdf**: LGPL-3.0.
- **pikepdf**: MPL-2.0.
- **pypdf**: BSD-3-Clause.
- **pypdfium2**: Apache-2.0 / BSD-3-Clause.
- **Pillow**: MIT-CMU.

Antes de publicar binarios conviene incluir los textos/avisos de estas
dependencias en el paquete (por ejemplo, un `THIRD_PARTY_LICENSES`).

Si en el futuro integras componentes **AGPL** (PyMuPDF, Ghostscript), el conjunto
distribuido quedará sujeto a AGPL; valora entonces si asumirlo o usar alternativas
permisivas.
