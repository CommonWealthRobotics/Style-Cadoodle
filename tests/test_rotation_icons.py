import importlib.util
import json
import re
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("export_rotation", ROOT / "imageSource/export-rotation.py")
EXPORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EXPORT)
PALETTES = json.loads((EXPORT.SOURCES / "palettes.json").read_text())


class RotationIconsTest(unittest.TestCase):
    def test_every_theme_has_its_own_three_textures(self):
        self.assertEqual({p.stem for p in ROOT.glob("*.css")}, {p["theme"] for p in PALETTES})
        selectors = {"rotate": ".rotation-handle", "rotateSelected": ".rotation-handle:highlighted", "fullCircle": ".rotation-circle"}
        for palette in PALETTES:
            css = (ROOT / (palette["theme"] + ".css")).read_text()
            for name, selector in selectors.items():
                with self.subTest(theme=palette["theme"], asset=name):
                    urls = re.findall(re.escape(selector) + r'\s*\{\s*-fx-image:\s*url\("([^"]+)"\)', css)
                    self.assertEqual(urls, ["rotation/" + palette["directory"] + "/" + name + ".png"])
                    self.assertTrue((ROOT / urls[0]).is_file())

    def test_exports_preserve_dimensions_alpha_and_are_reproducible(self):
        for name, role in EXPORT.ASSETS.items():
            with Image.open(EXPORT.SOURCES / (name + ".png")) as image:
                source = image.convert("RGBA")
            for palette in PALETTES:
                with self.subTest(theme=palette["theme"], asset=name):
                    with Image.open(ROOT / "rotation" / palette["directory"] / (name + ".png")) as image:
                        actual = image.convert("RGBA")
                    self.assertEqual(actual.size, source.size)
                    self.assertEqual(actual.getchannel("A").tobytes(), source.getchannel("A").tobytes())
                    expected = EXPORT.recolor(source, palette[role], shaded=role == "circle")
                    self.assertEqual(actual.tobytes(), expected.tobytes())
                    self.assertIn(EXPORT.rgb(palette[role]) + (255,), set(actual.getdata()))

    def test_dark_idle_is_white_and_active_is_distinct(self):
        for palette in PALETTES:
            self.assertNotEqual(palette["idle"], palette["selected"])
            if palette["dark"]:
                self.assertEqual(palette["idle"], "#ffffff")

    def test_solid_fill_contrast_including_half_opacity_and_gradient(self):
        for palette in PALETTES:
            stops = list(map(EXPORT.rgb, palette["backgrounds"]))
            backgrounds = [tuple(a + (b - a) * step / 100 for a, b in zip(stops[0], stops[-1])) for step in range(101)]
            for role in EXPORT.ASSETS.values():
                opacity = EXPORT.CIRCLE_OPACITY if role == "circle" else 1
                with self.subTest(theme=palette["theme"], role=role):
                    self.assertGreaterEqual(min(EXPORT.contrast(EXPORT.rgb(palette[role]), bg, opacity) for bg in backgrounds), 3)

    def test_circle_shading_white_details_and_transparent_rgb(self):
        source = Image.new("RGBA", (5, 1))
        source.putdata([(255, 128, 0, 255), (220, 20, 60, 253), (255, 255, 255, 180), (0, 0, 0, 0), (255, 255, 255, 0)])
        result = list(EXPORT.recolor(source, "#cdd6f4", shaded=True).getdata())
        self.assertEqual(result[0], (205, 214, 244, 255))
        self.assertLess(EXPORT.luminance(result[1][:3]), EXPORT.luminance(result[0][:3]))
        self.assertEqual(result[2:], list(source.getdata())[2:])
        self.assertEqual(result[1][3], 253)


if __name__ == "__main__":
    unittest.main()
