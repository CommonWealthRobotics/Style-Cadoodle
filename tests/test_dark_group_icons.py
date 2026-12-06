import re
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


class DarkGroupIconsTest(unittest.TestCase):
    def test_dark_themes_have_light_fill_and_white_outlines(self):
        for theme, fill in [('Dark-Blue', (205, 214, 244)),
                            ('High-Contrast', (255, 255, 255)),
                            ('Clinical Dark', (230, 234, 236))]:
            with self.subTest(theme=theme):
                css = (ROOT / (theme + '.css')).read_text()
                asset = re.search(r'\.groupButton-image-view\s*\{\s*-fx-image:\s*url\("([^"]+)"\)', css).group(1)
                with Image.open(ROOT / asset) as image:
                    pixels = set(image.convert('RGBA').getdata())
                    self.assertTrue(fill + (255,) in pixels, "Missing theme light interior")
                    self.assertTrue((255, 255, 255, 255) in pixels, "Missing white outlines")
                    self.assertTrue(any(pixel[3] == 0 for pixel in pixels))
                    self.assertNotIn((0, 0, 0, 255), pixels)


if __name__ == '__main__':
    unittest.main()
