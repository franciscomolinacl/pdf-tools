# Historial de cambios

## 0.2.0 — 2026-12-11

Segunda versión: optimización, edición visual y seguridad.

### Herramientas

- **Comprimir PDF** (`compress`): modo sin pérdida (recomprime flujos y elimina
  objetos duplicados) y modo raster (renderiza páginas a JPEG con DPI y calidad
  configurables).
- **Marca de agua** (`watermark`): texto centrado, opacidad, ángulo, tamaño
  automático o fijo y selección de páginas.
- **Numeración de páginas** (`number`): «Página N de M», seis posiciones,
  número inicial y tamaño de fuente.
- **Proteger / desproteger** (`protect` / `unprotect`): cifrado AES-256,
  contraseña de apertura y de propietario, y permisos de impresión/copia.
- **Editar metadatos en la GUI**: título, autor, asunto, creador, palabras clave
  y productor.

### Interfaces

- Catálogo de 13 herramientas, todas con panel asignado en la GUI.
- Nuevos paneles: Comprimir, Marca de agua, Numerar páginas, Proteger y Editar
  metadatos.
- Nuevos comandos de CLI: `compress`, `watermark`, `number`, `protect` y
  `unprotect`.
- Validaciones en español y ejecución en segundo plano en las operaciones nuevas.

### Paquete Linux

- Versión 0.2.0 del proyecto y del paquete Python.
- `pikepdf` pasa a ser dependencia directa para el cifrado; incluye qpdf en el
  wheel.
- El AppImage 0.2.0 se recompila con `packaging/build_in_container.sh` y
  `packaging/build_appimage.sh`, y se publica junto a `SHA256SUMS`.

### Pruebas

- 36 tests (`python3 -m pytest`), incluidos los nuevos `tests/test_v2.py`.

### Licencias

- Sin cambios de licencia: GPL-3.0-or-later y avisos de terceros en
  `THIRD_PARTY_LICENSES.md`.

### Pendiente

- Empaquetado para Windows (se compilará en una VM Windows 11).
- Recompilar y publicar el AppImage 0.2.0.

## 0.1.0 — 2026-12-09

Primera versión pública. Enfoque **offline, sin cuotas ni registro**.

### Herramientas

- Unir varios PDF en uno.
- Dividir por páginas, cada N páginas o por rangos.
- Extraer páginas concretas.
- Reordenar páginas.
- Rotar páginas (90°, 180°, 270°).
- Convertir imágenes (PNG, JPEG, etc.) en PDF.
- Exportar páginas PDF a imágenes (PNG/JPEG) con DPI configurable.
- Leer y escribir metadatos (título, autor, asunto, palabras clave).

### Interfaces

- GUI de escritorio con PySide6: catálogo de herramientas, paneles por tarea y
  ejecución en segundo plano con progreso.
- CLI integrada en el mismo ejecutable:

  ```bash
  pdftools --help
  pdftools merge -o unido.pdf a.pdf b.pdf
  ```

### Paquete Linux

- **AppImage x86_64** de un solo archivo (~58 MB), sin instalar Python ni
  dependencias.
- Compilado en Ubuntu 22.04 → requiere **glibc ≥ 2.35**
  (Ubuntu 22.04+, Debian 12+, Fedora 36+).
- Probado en Fedora 45 con **X11, Wayland y offscreen**.
- Incluye Python 3.10, PySide6 6.12.1, Qt 6.12.1, PDFium, pypdf 7.3.1,
  img2pdf 0.6.3, pikepdf 10.13, lxml 6.2.1 y Pillow 12.3.0.
- Bundle de ~154 MB sin comprimir; plugins y traducciones no usados se filtran
  en `packaging/PDFTools.spec`.
- `SHA256SUMS` generado junto al AppImage.
- Icono, archivo `.desktop`, `AppRun` y documentación de licencias incluidos.

### Licencias

- Proyecto bajo **GPL-3.0-or-later**.
- Avisos y textos de terceros en `THIRD_PARTY_LICENSES.md` y `licenses/`.
- Cumplimiento LGPL: bibliotecas Qt/PySide6 enlazadas dinámicamente y
  reemplazables extrayendo el AppImage.

### Pendiente

- Empaquetado para Windows (se compilará en una VM Windows 11).
