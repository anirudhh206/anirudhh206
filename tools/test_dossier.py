"""Checks that the README, the generated plates and the committed assets agree.

Run:  python3 -m unittest discover tools
Skipped when fonttools is not installed, because the plates cannot be built without it.
"""
import html
import pathlib
import re
import sys
import unittest
import xml.dom.minidom
from importlib.util import find_spec

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
ASSET_DIR = ROOT / "assets" / "dossier"
MAX_PLATE_BYTES = 90 * 1024
FORBIDDEN = ("<script", "xlink:href", "@import", "foreignObject", "https://", "<image")


@unittest.skipUnless(find_spec("fontTools"), "fonttools is required to build the plates")
class DossierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "tools"))
        import build_dossier
        from dossier.kit import NARROW, WIDE, load_fonts

        cls.plates = build_dossier.PLATES
        cls.built = {
            (name, width): build(load_fonts(), width)
            for name, build in cls.plates.items()
            for width in (WIDE, NARROW)
        }
        cls.readme = README.read_text(encoding="utf-8")

    @staticmethod
    def _alt_of(svg):
        return html.unescape(re.search(r'aria-label="([^"]*)"', svg).group(1))

    def test_every_plate_is_in_the_readme_with_the_same_alt_text(self):
        readme_alts = {
            src: html.unescape(alt)
            for src, alt in re.findall(r'<img src="assets/dossier/([\w-]+)\.svg" alt="([^"]*)"', self.readme)
        }
        self.assertEqual(sorted(readme_alts), sorted(self.plates), "README and builder list different plates")
        for name, alt in readme_alts.items():
            wide = next(svg for (plate, _), svg in self.built.items() if plate == name)
            self.assertEqual(alt, self._alt_of(wide), f"alt text of {name} is out of date")

    def test_every_asset_the_readme_names_exists(self):
        for path in re.findall(r'(?:src|srcset)="(assets/[^"]+)"', self.readme):
            self.assertTrue((ROOT / path).exists(), f"{path} is missing")

    def test_every_plate_is_valid_svg_with_no_external_references(self):
        for (name, width), svg in self.built.items():
            with self.subTest(plate=name, width=width):
                xml.dom.minidom.parseString(svg.encode("utf-8"))
                for needle in FORBIDDEN:
                    self.assertNotIn(needle, svg.replace('xmlns="http://www.w3.org/2000/svg"', ""))
                self.assertIn("prefers-reduced-motion", svg)

    def test_every_plate_stays_within_its_size_budget(self):
        for (name, width), svg in self.built.items():
            with self.subTest(plate=name, width=width):
                self.assertLess(len(svg.encode("utf-8")), MAX_PLATE_BYTES)

    def test_committed_assets_exist_for_both_widths(self):
        for name in self.plates:
            for suffix in ("", "-narrow"):
                self.assertTrue((ASSET_DIR / f"{name}{suffix}.svg").exists(), f"{name}{suffix}.svg is missing")


if __name__ == "__main__":
    unittest.main()
