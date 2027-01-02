import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
DARK_THEMES = {'Clinical Dark', 'Dark-Blue', 'High-Contrast'}


class GameControllerIconsTest(unittest.TestCase):
    def test_every_theme_resolves_a_dedicated_icon_for_its_background(self):
        themes = sorted(ROOT.glob('*.css'))
        self.assertTrue(themes)
        for css in themes:
            with self.subTest(theme=css.stem):
                text = re.sub(r'/\*.*?\*/', '', css.read_text(), flags=re.S)
                matches = re.findall(
                    r'\.game-controller-icon\s*\{\s*'
                    r'-fx-image:\s*url\("([^"]+)"\)\s*;\s*\}', text)
                variant = 'dark' if css.stem in DARK_THEMES else 'light'
                self.assertEqual(matches, [variant + '/game-controller.png'])
                self.assertTrue((ROOT / matches[0]).is_file())
                advanced = re.findall(
                    r'\.advanced-config-icon\s*\{\s*'
                    r'-fx-image:\s*url\("([^"]+)"\)', text)
                folder = 'clinical' if css.stem.startswith('Clinical ') else variant
                self.assertEqual(advanced, [folder + '/Advanced-Configuration.png'])

    def test_variants_have_transparency_and_editable_sources(self):
        for variant, source in [('light', 'game-controller.svg'),
                                ('dark', 'game-controller-dark.svg')]:
            with self.subTest(variant=variant):
                with Image.open(ROOT / variant / 'game-controller.png') as image:
                    image.load()
                    self.assertEqual(image.size, (96, 96))
                    self.assertEqual(image.mode, 'RGBA')
                    self.assertEqual(image.getchannel('A').getextrema(), (0, 255))
                svg = ElementTree.parse(ROOT / 'imageSource' / source).getroot()
                self.assertEqual(svg.tag, '{http://www.w3.org/2000/svg}svg')
                self.assertEqual(svg.attrib['viewBox'], '0 0 96 96')
        with Image.open(ROOT / 'light/game-controller.png') as light:
            with Image.open(ROOT / 'dark/game-controller.png') as dark:
                self.assertIsNotNone(ImageChops.difference(
                    light.convert('RGB'), dark.convert('RGB')).getbbox())


if __name__ == '__main__':
    unittest.main()
