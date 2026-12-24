"""Generate the profile's visuals as self-contained dark SVG plates.

Run:  python tools/build_visuals.py [plate ...]

Each plate is built twice: wide for desktop and `-narrow` for phones (320 px canvas).

Needs fontTools. Lettering is converted to outlines, so the images need no fonts at view time.
Figures draw only numbers and facts taken from the projects' own READMEs and logs; the hero's
depth chart is a schematic, not market data. See tools/visuals/ for one module per plate.
"""
import importlib
import sys

from visuals.kit import ASSETS, ROOT, load_fonts

PLATES = ["hero", "auron", "ashlar", "xypher", "cortex", "numerai", "cognify", "timeline"]


def main(selected):
    ASSETS.mkdir(exist_ok=True)
    fonts = load_fonts()
    for name in selected:
        module = importlib.import_module(f"visuals.{name}")
        for suffix, build in (("", module.build), ("-narrow", module.build_narrow)):
            # The "-dark" suffix keeps the file names stable; dark is the only design.
            target = ASSETS / f"{name}{suffix}-dark.svg"
            target.write_text(build(fonts), encoding="utf-8")
            print("wrote", target.relative_to(ROOT), f"({target.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main(sys.argv[1:] or PLATES)
