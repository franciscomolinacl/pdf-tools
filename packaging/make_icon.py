"""Genera el icono de PDF Tools (packaging/pdftools.png)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "pdftools.png"
PACKAGE_ICON = ROOT.parent / "pdftools" / "gui" / "assets" / "pdftools.png"
FONT = "/usr/share/fonts/google-noto/NotoSans-Bold.ttf"

SIZE = 1024  # se dibuja grande y se reduce para suavizar bordes
RED = "#D32F2F"
RED_DARK = "#B71C1C"
PINK = "#FFCDD2"


def build() -> Image.Image:
    image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        [0, 0, SIZE - 1, SIZE - 1], radius=210, fill=RED
    )

    left, top, right, bottom = 250, 165, 774, 859
    fold = 150
    draw.polygon(
        [
            (left, top),
            (right - fold, top),
            (right, top + fold),
            (right, bottom),
            (left, bottom),
        ],
        fill="#FFFFFF",
    )
    draw.polygon(
        [
            (right - fold, top),
            (right, top + fold),
            (right - fold, top + fold),
        ],
        fill=PINK,
    )
    draw.line(
        [(right - fold, top), (right - fold, top + fold), (right, top + fold)],
        fill=RED_DARK,
        width=6,
    )

    font = ImageFont.truetype(FONT, 230)
    draw.text(
        ((left + right) / 2, 570),
        "PDF",
        font=font,
        fill=RED,
        anchor="mm",
    )
    return image


def main() -> None:
    image = build().resize((512, 512), Image.LANCZOS)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    PACKAGE_ICON.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT)
    image.save(PACKAGE_ICON)
    print(f"Icono generado: {OUTPUT}")
    print(f"Copiado a: {PACKAGE_ICON}")


if __name__ == "__main__":
    main()
