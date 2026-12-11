# Avisos de terceros — PDF Tools

PDF Tools se distribuye bajo **GPL-3.0-or-later** (ver [`LICENSE`](LICENSE)).
Este documento enumera los componentes de terceros incluidos en el paquete
portable y sus licencias. Los textos completos están en el directorio
[`licenses/`](licenses/).

Paquete de referencia: **PDF Tools 0.2.0**, AppImage Linux x86_64, compilado en
Ubuntu 22.04 (glibc 2.35). Las versiones de las dependencias son las verificadas
en el último AppImage construido (0.1.0); se revisarán al recompilar el 0.2.0 y
pueden variar ligeramente con dependencias más recientes.

## Dependencias directas de la aplicación

| Componente | Versión empaquetada | Licencia | Texto |
|---|---|---|---|
| Python | 3.10.12 | PSF-2.0 | [`PSF-2.0.txt`](licenses/PSF-2.0.txt) |
| PySide6 / Shiboken6 | 6.12.1 | LGPL-3.0-only (usada como LGPL-3.0) | [`LGPL-3.0.txt`](licenses/LGPL-3.0.txt) |
| Qt 6 | 6.12.1 (incluido con PySide6) | LGPL-3.0 (módulos usados) | [`LGPL-3.0.txt`](licenses/LGPL-3.0.txt) |
| pypdf | 7.3.1 | BSD-3-Clause | [`BSD-3-Clause.txt`](licenses/BSD-3-Clause.txt) |
| pypdfium2 | 5.15.2 | Apache-2.0 OR BSD-3-Clause | [`Apache-2.0.txt`](licenses/Apache-2.0.txt), [`BSD-3-Clause.txt`](licenses/BSD-3-Clause.txt) |
| PDFium (incluido en pypdfium2) | — | BSD-3-Clause | [`BSD-3-Clause.txt`](licenses/BSD-3-Clause.txt) |
| img2pdf | 0.6.3 | LGPL-3.0 | [`LGPL-3.0.txt`](licenses/LGPL-3.0.txt) |
| pikepdf | 10.13.0.post1 | MPL-2.0 | [`MPL-2.0.txt`](licenses/MPL-2.0.txt) |
| qpdf (incluido por pikepdf) | 12.3.2 | Apache-2.0 | [`Apache-2.0.txt`](licenses/Apache-2.0.txt) |
| lxml | 6.2.1 | BSD-3-Clause | [`BSD-3-Clause.txt`](licenses/BSD-3-Clause.txt) |
| Pillow | 12.3.0 | MIT-CMU | [`MIT-CMU.txt`](licenses/MIT-CMU.txt) |
| PyInstaller (bootloader) | 6.22.3 | GPL-2.0-or-later WITH Bootloader-exception | [`PyInstaller.txt`](licenses/PyInstaller.txt) |

Qt incluye a su vez componentes de terceros con sus propios avisos. La lista
completa y sus textos están en el árbol de código fuente de Qt:
<https://code.qt.io/cgit/qt/qtbase.git/tree/LICENSES>.

## Bibliotecas del sistema y de soporte incluidas en el AppImage

Estas bibliotecas se enlazan dinámicamente y se incluyen para que el paquete
funcione sin depender de la distribución destino.

| Componente | Licencia | Texto |
|---|---|---|
| glib / gio / gmodule / gobject | LGPL-2.1-or-later | [`LGPL-2.1-only.txt`](licenses/LGPL-2.1-only.txt) |
| ICU (datos de internacionalización) | Unicode-DFS-2016 | [`Unicode-DFS-2016.txt`](licenses/Unicode-DFS-2016.txt) |
| OpenSSL (libcrypto, libssl) | Apache-2.0 | [`Apache-2.0.txt`](licenses/Apache-2.0.txt) |
| readline | GPL-3.0-or-later | [`LICENSE`](LICENSE) |
| zlib | Zlib | [`Zlib.txt`](licenses/Zlib.txt) |
| zstd | BSD-3-Clause | [`BSD-3-Clause.txt`](licenses/BSD-3-Clause.txt) |
| Brotli | MIT | [`MIT.txt`](licenses/MIT.txt) |
| libpng | Libpng-2.0 | [`Libpng-2.0.txt`](licenses/Libpng-2.0.txt) |
| libjpeg-turbo | BSD-3-Clause / IJG / Zlib | [`BSD-3-Clause.txt`](licenses/BSD-3-Clause.txt), [`Zlib.txt`](licenses/Zlib.txt) |
| libtiff | libtiff | [`libtiff.txt`](licenses/libtiff.txt) |
| OpenJPEG | BSD-2-Clause | [`BSD-2-Clause.txt`](licenses/BSD-2-Clause.txt) |
| libwebp | BSD-3-Clause | [`BSD-3-Clause.txt`](licenses/BSD-3-Clause.txt) |
| libavif | BSD-2-Clause | [`BSD-2-Clause.txt`](licenses/BSD-2-Clause.txt) |
| Little CMS (lcms2) | MIT | [`MIT.txt`](licenses/MIT.txt) |
| FreeType | FTL | [`FTL.txt`](licenses/FTL.txt) |
| fontconfig | MIT | [`MIT.txt`](licenses/MIT.txt) |
| Expat | MIT | [`MIT.txt`](licenses/MIT.txt) |
| libffi | MIT | [`MIT.txt`](licenses/MIT.txt) |
| libX11 / libXau / libXdmcp / libxcb* / xkbcommon | MIT / X11 | [`MIT.txt`](licenses/MIT.txt), [`X11.txt`](licenses/X11.txt) |
| libmpdec | BSD-2-Clause | [`BSD-2-Clause.txt`](licenses/BSD-2-Clause.txt) |
| libgcc_s / libstdc++ | GPL-3.0-or-later WITH GCC-exception-3.1 | [`LICENSE`](LICENSE), [`GCC-exception-3.1.txt`](licenses/GCC-exception-3.1.txt) |
| libselinux | Dominio público | — |
| liblzma (xz) | Dominio público / 0BSD | — |
| ncurses / tinfo | Licencia tipo MIT | [`MIT.txt`](licenses/MIT.txt) |
| libblkid / libmount | LGPL-2.1-or-later | [`LGPL-2.1-only.txt`](licenses/LGPL-2.1-only.txt) |
| libuuid | BSD-3-Clause | [`BSD-3-Clause.txt`](licenses/BSD-3-Clause.txt) |
| MIT Kerberos (libkrb5, libgssapi_krb5, libk5crypto) | MIT | [`MIT.txt`](licenses/MIT.txt) |
| libkeyutils | LGPL-2.1-or-later | [`LGPL-2.1-only.txt`](licenses/LGPL-2.1-only.txt) |
| pcre2 | BSD-3-Clause | [`BSD-3-Clause.txt`](licenses/BSD-3-Clause.txt) |
| libbsd / libmd | BSD-2-Clause / ISC | [`BSD-2-Clause.txt`](licenses/BSD-2-Clause.txt) |
| libadwaita (plugin de decoración Wayland) | LGPL-2.1-or-later | [`LGPL-2.1-only.txt`](licenses/LGPL-2.1-only.txt) |

## Cumplimiento de LGPL (Qt / PySide6, img2pdf)

Qt, PySide6, Shiboken6, img2pdf y glib se distribuyen bajo LGPL. Para cumplir
sus condiciones, este paquete:

- Incluye el **texto completo** de la licencia LGPL-3.0 y LGPL-2.1.
- Mantiene esas bibliotecas **enlazadas dinámicamente** (archivos `.so`
  separados), no integradas estáticamente en el ejecutable.
- Permite **sustituir o reenlazar** las bibliotecas: el AppImage se puede
  extraer y modificar con `--appimage-extract`, y las bibliotecas están en
  `usr/bin/_internal/`.
- Incluye el código fuente de PDF Tools y las instrucciones de compilación en
  <https://github.com/franciscomolinacl/pdf-tools>.

Las bibliotecas del sistema se enlazan de forma dinámica, por lo que el usuario
puede reemplazarlas por las de su distribución si lo necesita.

## Notas

- Este archivo es informativo y no constituye asesoramiento legal.
- Si añades nuevas dependencias (por ejemplo OCR o compresión con Ghostscript),
  actualiza esta lista y los textos de `licenses/`. Ghostscript es **AGPL** y
  cambiaría las obligaciones del proyecto.
- Al recompilar, verifica las versiones reales y añade los avisos que falten.
