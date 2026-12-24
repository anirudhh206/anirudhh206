"""Shared pieces for the dossier plates: palette, outlined lettering, text layout and the plate builder.

All lettering is converted to glyph outlines with fontTools, so it renders identically on every
device (GitHub serves README images in a sandbox that blocks web fonts). The fonts are static Latin
subsets in tools/fonts, each under the SIL Open Font License (licence files sit beside them).
"""
import pathlib
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
ASSETS = ROOT / "assets" / "dossier"
FONT_DIR = ROOT / "tools" / "fonts"

WIDE, NARROW = 830, 320  # canvas widths: GitHub shows the README column 846 px wide on desktop, 294 px on a phone
GUTTER = 10  # transparent strip under each plate: GitHub puts no margin between an image and the text below

# The brief's palette. "faint" reaches only 3.9:1 on void, so it is used for rules and decoration, never
# for small text; small text uses "soft" (8.0:1). "signal" is crimson lifted to 5.5:1 for the few
# places crimson has to be read as text.
PALETTE = dict(
    void="#08090C", surface="#101217", raised="#171A21", ink="#E8E9ED", soft="#A0A4AE",
    faint="#686E7B", crimson="#B91C2C", ember="#76202A", rule="#292D36", signal="#EE4B5E",
)

FACE_FILES = {
    "title": "SpaceGrotesk-Bold.ttf",
    "head": "SpaceGrotesk-Medium.ttf",
    "body": "Inter-Regular.ttf",
    "strong": "Inter-SemiBold.ttf",
    "mono": "JetBrainsMono-Regular.ttf",
    "label": "JetBrainsMono-Medium.ttf",
}

GLYPH_EM = 1000  # outlines are stored per 1000-unit em, rounded to whole units (under 0.02 px at the largest size)
REDUCED_MOTION = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
BASE_MOTION = (
    "@keyframes rise{from{opacity:0}to{opacity:1}}"
    "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
    "@keyframes live{0%,100%{opacity:.45}50%{opacity:1}}"
    "@keyframes ping{0%{opacity:0;transform:scale(.5)}15%{opacity:.5}100%{opacity:0;transform:scale(2.4)}}"
    ".live{animation:live 4.4s ease-in-out infinite}"
    ".ping{transform-box:fill-box;transform-origin:center;opacity:0;animation:ping 4.4s ease-out infinite}"
)


def number(value):
    return f"{value:.1f}".removesuffix(".0")


class Outliner:
    """Glyph outlines from one font file, as SVG path data in a 1000-unit em (no kerning)."""

    def __init__(self, font_path):
        self.font = TTFont(font_path)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.units = self.font["head"].unitsPerEm
        self._outlines = {}

    def advance(self, char, size):
        return self.font["hmtx"][self._glyph_name(char)][0] * size / self.units

    def outline(self, char):
        """Path data for one glyph, y pointing down."""
        if char not in self._outlines:
            scale = GLYPH_EM / self.units
            pen = SVGPathPen(self.glyphs, ntos=lambda value: str(round(value)))
            self.glyphs[self._glyph_name(char)].draw(TransformPen(pen, (scale, 0, 0, -scale, 0, 0)))
            self._outlines[char] = pen.getCommands()
        return self._outlines[char]

    def _glyph_name(self, char):
        try:
            return self.cmap[ord(char)]
        except KeyError:
            raise KeyError(f"{char!r} (U+{ord(char):04X}) is not in the font subset; add it to the subset text") from None


def load_fonts():
    return {face: Outliner(FONT_DIR / file) for face, file in FACE_FILES.items()}


class Plate:
    """One plate's drawing surface: collects CSS, defs and shapes, then renders a complete SVG."""

    def __init__(self, fonts, width, alt, dotted=True):
        self.fonts = fonts
        self.width = width
        self.narrow = width == NARROW
        self.margin = 16 if self.narrow else 28
        self.alt = alt
        self.dotted = dotted
        self.css = [self._base_css()]
        self.defs = []
        self.shapes = []
        self.glyph_defs = {}

    @staticmethod
    def _base_css():
        rules = []
        for name, color in PALETTE.items():
            rules.append(f".f-{name}{{fill:{color}}}.s-{name}{{stroke:{color};fill:none}}")
        rules.append(".hair{stroke-width:1}.round{stroke-linecap:round;stroke-linejoin:round}")
        return "".join(rules) + BASE_MOTION + REDUCED_MOTION

    @property
    def content_width(self):
        return self.width - 2 * self.margin

    def style(self, css):
        self.css.append(css)

    def define(self, markup):
        self.defs.append(markup)

    def add(self, markup):
        self.shapes.append(markup)

    def measure(self, string, size, face="body", tracking=0.0):
        outliner = self.fonts[face]
        return sum(outliner.advance(char, size) + tracking for char in string) - tracking

    def text(self, classes, string, x, baseline, size, face="body", anchor="start", tracking=0.0, emerge=None):
        """Set a string as reused glyph outlines, so each distinct glyph is stored once per file.

        With emerge=(start, step) in seconds, each glyph gets an animation-delay that grows with its
        position, so a stylesheet rule on `use` can reveal the string letter by letter.
        """
        outliner = self.fonts[face]
        start = x
        if anchor == "end":
            start -= self.measure(string, size, face, tracking)
        elif anchor == "middle":
            start -= self.measure(string, size, face, tracking) / 2
        # One transform per line; each glyph is placed by an integer offset in 1000-unit em coordinates.
        to_units = GLYPH_EM / size
        scale = f"{size / GLYPH_EM:.5f}".rstrip("0")
        offset = 0.0
        uses = []
        for index, char in enumerate(string):
            if outliner.outline(char):
                glyph_id = f"{face[:2]}{ord(char)}"
                self.glyph_defs[glyph_id] = outliner.outline(char)
                delay = f' style="animation-delay:{emerge[0] + emerge[1] * index:.2f}s"' if emerge else ""
                uses.append(f'<use href="#{glyph_id}" x="{round(offset * to_units)}"{delay}/>')
            offset += outliner.advance(char, size) + tracking
        self.shapes.append(
            f'<g class="{classes}" transform="translate({number(start)} {number(baseline)}) scale({scale})">{"".join(uses)}</g>'
        )

    def wrap(self, string, max_width, size, face="body", tracking=0.0):
        lines, current = [], ""
        for word in string.split():
            candidate = f"{current} {word}".strip()
            if current and self.measure(candidate, size, face, tracking) > max_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines

    def paragraph(self, classes, string, x, baseline, max_width, size, face="body", leading=None, tracking=0.0):
        """Set wrapped text from the first baseline down; returns the baseline the next line would take."""
        leading = leading or size * 1.55
        for line in self.wrap(string, max_width, size, face, tracking):
            self.text(classes, line, x, baseline, size, face, tracking=tracking)
            baseline += leading
        return baseline

    def header(self, label, meta=None):
        """Plate header: a crimson marker, the section label, optional metadata and a ruled underline.

        Returns the y of the rule; content starts below it.
        """
        m = self.margin
        self.add(f'<rect class="f-crimson" x="{m}" y="25" width="6" height="6"/>')
        self.text("f-soft", label, m + 16, 32, 11, "label", tracking=1.2)
        if meta and not self.narrow:
            self.text("f-soft", meta, self.width - m, 32, 11, "mono", "end", tracking=0.6)
        self.add(
            f'<path class="s-rule hair" d="M{m} 46 H{self.width - m}"/>'
            f'<path class="s-crimson" style="stroke-width:2" d="M{m} 46 h36"/>'
        )
        return 46

    def _surface(self, height):
        """Background, a faint dot grid and registration marks at the four corners."""
        w = self.width
        corners = "".join(
            f"M{x + dx * 10} {y} H{x} V{y + dy * 10}"
            for x, y, dx, dy in ((8, 8, 1, 1), (w - 8, 8, -1, 1), (8, height - 8, 1, -1), (w - 8, height - 8, -1, -1))
        )
        grid = f'<rect width="{w}" height="{height}" fill="url(#dots)" opacity=".55"/>' if self.dotted else ""
        return (
            f'<rect width="{w}" height="{height}" fill="{PALETTE["void"]}"/>{grid}'
            f'<path class="s-rule hair" d="{corners}"/>'
        )

    def render(self, height):
        label = escape(self.alt, {'"': "&quot;"})
        glyphs = "".join(f'<path id="{glyph_id}" d="{d}"/>' for glyph_id, d in sorted(self.glyph_defs.items()))
        dots = (
            '<pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r=".7" fill="{PALETTE["rule"]}"/></pattern>'
        )
        total = height + GUTTER
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {total}" '
            f'width="{self.width}" height="{total}" role="img" aria-label="{label}">\n'
            f"<title>{label}</title>\n<style>{''.join(self.css)}</style>\n"
            f"<defs>{dots}{''.join(self.defs)}{glyphs}</defs>"
            f"{self._surface(height)}{''.join(self.shapes)}\n</svg>\n"
        )
