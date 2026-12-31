import re
import unittest
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
DARK_THEMES = {'Clinical Dark', 'Dark-Blue', 'High-Contrast'}


class CalibrationStandIconsTest(unittest.TestCase):
    def test_every_theme_resolves_an_icon_for_its_background(self):
        themes = sorted(ROOT.glob('*.css'))
        self.assertTrue(themes)
        for css in themes:
            with self.subTest(theme=css.stem):
                matches = re.findall(
                    r'#calibrationStandButton\s+\.image-view\s*\{\s*'
                    r'-fx-image:\s*url\("([^"]+)"\)', css.read_text())
                variant = 'dark' if css.stem in DARK_THEMES else 'light'
                self.assertEqual(matches, [variant + '/calibrationStand.png'])
                with Image.open(ROOT / matches[0]) as image:
                    image.load()
                    self.assertEqual(image.size, (96, 96))
                    self.assertEqual(image.mode, 'RGBA')
                    self.assertEqual(image.getchannel('A').getextrema(), (0, 255))

    def test_variants_are_distinct_and_have_editable_sources(self):
        for filename in ['calibrationStand.svg', 'calibrationStand-dark.svg']:
            self.assertTrue((ROOT / 'imageSource' / filename).is_file())
        with Image.open(ROOT / 'light/calibrationStand.png') as light:
            with Image.open(ROOT / 'dark/calibrationStand.png') as dark:
                difference = ImageChops.difference(light.convert('RGB'), dark.convert('RGB'))
                self.assertIsNotNone(difference.getbbox())


if __name__ == '__main__':
    unittest.main()
