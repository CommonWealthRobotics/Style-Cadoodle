#!/usr/bin/env python3
"""Export palette-specific rotation textures and optionally a viewport preview; requires Pillow."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "imageSource" / "rotation"
ASSETS = {"rotate": "idle", "rotateSelected": "selected", "fullCircle": "circle"}
CIRCLE_OPACITY = 0.5


def rgb(color):
    return ImageColor.getrgb(color)


def luminance(color):
    channels = [c / 255 for c in color]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return sum(c * w for c, w in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(foreground, background, opacity=1):
    blended = tuple(f * opacity + b * (1 - opacity) for f, b in zip(foreground, background))
    light, dark = sorted((luminance(blended), luminance(background)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def recolor(source, color, shaded=False):
    target = rgb(color)
    result = source.copy()
    if shaded:
        # The circle has orange fill and crimson outlines; retain their luminance ratio.
        reference = luminance((255, 128, 0))
        colors = {pixel[:3] for pixel in source.getdata() if pixel[3]}
        lookup = {}
        for original in colors:
            if original == (255, 255, 255):
                lookup[original] = original
            else:
                scale = min(1, luminance(original) / reference)
                # Scale in linear light, then encode to sRGB.
                channels = [c / 255 for c in target]
                linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
                values = [c * scale for c in linear]
                lookup[original] = tuple(round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)) for c in values)
        result.putdata([lookup[p[:3]] + (p[3],) if p[3] else p for p in source.getdata()])
    else:
        result.putdata([target + (p[3],) if p[3] else p for p in source.getdata()])
    return result


def preview(palettes, destination):
    # One panel per CSS gradient stop; circles use their actual runtime opacity.
    width, row_height = 1080, 260
    sheet = Image.new("RGB", (width, row_height * len(palettes)), "#eeeeee")
    draw = ImageDraw.Draw(sheet)
    for row, palette in enumerate(palettes):
        top = row * row_height
        draw.text((12, top + 8), palette["theme"] + " | idle / selected / circle (50%)", fill="black")
        for column, background in enumerate(palette["backgrounds"]):
            left = column * 540
            panel = Image.new("RGBA", (540, 220), background)
            for index, (name, role) in enumerate(ASSETS.items()):
                with Image.open(ROOT / "rotation" / palette["directory"] / (name + ".png")) as image:
                    icon = image.convert("RGBA")
                icon.thumbnail((155, 155), Image.Resampling.LANCZOS)
                opacity = CIRCLE_OPACITY if role == "circle" else 1
                icon.putalpha(icon.getchannel("A").point(lambda a: round(a * opacity)))
                panel.alpha_composite(icon, (index * 175 + (175 - icon.width) // 2, 35 + (155 - icon.height) // 2))
                label = palette[role] + " %.2f:1" % contrast(rgb(palette[role]), rgb(background), opacity)
                ImageDraw.Draw(panel).text((index * 175 + 8, 200), label, fill="white" if palette["dark"] else "black")
            ImageDraw.Draw(panel).text((8, 8), "#view3d " + background, fill="white" if palette["dark"] else "black")
            sheet.paste(panel.convert("RGB"), (left, top + 30))
    destination.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", type=Path, help="Also write a contact sheet at this path")
    args = parser.parse_args()
    palettes = json.loads((SOURCES / "palettes.json").read_text())
    for palette in palettes:
        destination = ROOT / "rotation" / palette["directory"]
        destination.mkdir(parents=True, exist_ok=True)
        ratios = []
        for name, role in ASSETS.items():
            with Image.open(SOURCES / (name + ".png")) as image:
                source = image.convert("RGBA")
            recolor(source, palette[role], shaded=role == "circle").save(destination / (name + ".png"))
            opacity = CIRCLE_OPACITY if role == "circle" else 1
            ratios.append(role + "=%.2f:1" % min(contrast(rgb(palette[role]), rgb(bg), opacity) for bg in palette["backgrounds"]))
        print(palette["theme"] + ": " + ", ".join(ratios))
    if args.preview is not None:
        preview(palettes, args.preview)


if __name__ == "__main__":
    main()
