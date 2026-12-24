"""Shared pieces for the profile visuals: the dark palette, outlined lettering and the SVG plate builder.

All lettering is converted to glyph outlines with fontTools so it renders identically on every
device (GitHub's image sandbox blocks web fonts). Display type is Computer Modern (cmr10 from
matplotlib; the BaKoMa licence grants use "embedding into ... SVG" without fee or notice).
Labels are Cascadia Mono (SIL OFL).
"""
import math
import pathlib
import sys
import zlib
from dataclasses import dataclass
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
ASSETS = ROOT / "assets"
WIDTH = 830
NARROW_WIDTH = 320  # phone: GitHub shows the README 294 px wide on a 375 px screen

# One dark design. Each plate paints its own panel in GitHub's dark canvas colour, so it reads the
# same on a white page and disappears into the page in GitHub's default dark theme.
PALETTE = dict(ink="#E8ECF4", muted="#8A93A6", grid="#2A3345", bid="#38D9AE", ask="#FF7B5C", glow=0.55)
PANEL = "#0D1117"
PANEL_RADIUS = 8
WIDE_PADDING, NARROW_PADDING = 14, 6
GUTTER = 12  # transparent strip under the panel: GitHub puts no margin between an image and the text below

# The panel is lit from the middle and falls back to PANEL at the rim, so in GitHub's dark theme the
# plate has no visible edge and the diagram seems to hang in the dark.
SPOTLIGHT = (("0", "#172131"), (".55", "#0F1520"), ("1", PANEL))
# One soft beam crosses every plate. It moves for 40% of the period and rests offscreen for the rest,
# and each plate starts at its own phase, so the plates never pulse in unison.
BEAM_WIDTH = 240
BEAM_SKEW_DEGREES = 16
BEAM_PERIOD_SECONDS = 20
BEAM_PEAK_OPACITY = 0.09

REDUCED_MOTION = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def first_existing(*candidates):
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("None of these fonts exist: " + ", ".join(str(c) for c in candidates))


MATPLOTLIB_FONTS = "Lib/site-packages/matplotlib/mpl-data/fonts/ttf"
LABEL_FONT = first_existing(pathlib.Path("C:/Windows/Fonts/CascadiaMono.ttf"))
DISPLAY_FONT = first_existing(
    pathlib.Path(sys.prefix) / MATPLOTLIB_FONTS / "cmr10.ttf",
    pathlib.Path("D:/Anaconda") / MATPLOTLIB_FONTS / "cmr10.ttf",
)


def number(value):
    return f"{value:.1f}".removesuffix(".0")


GLYPH_EM = 1000  # glyph outlines are stored per 1000-unit em so one decimal is plenty


class Outliner:
    """Glyph outlines from a font file, as SVG path data in a 1000-unit em (no kerning)."""

    def __init__(self, font_path):
        self.font = TTFont(font_path)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.units = self.font["head"].unitsPerEm
        self._outlines = {}

    def advance(self, char, size):
        return self.font["hmtx"][self.cmap[ord(char)]][0] * size / self.units

    def width(self, text, size, tracking=0.0):
        return sum(self.advance(char, size) + tracking for char in text) - tracking

    def outline(self, char):
        """Path data for one glyph, y pointing down, in a 1000-unit em."""
        if char not in self._outlines:
            scale = GLYPH_EM / self.units
            pen = SVGPathPen(self.glyphs, ntos=number)
            self.glyphs[self.cmap[ord(char)]].draw(TransformPen(pen, (scale, 0, 0, -scale, 0, 0)))
            self._outlines[char] = pen.getCommands()
        return self._outlines[char]


@dataclass(frozen=True)
class Fonts:
    label: Outliner
    display: Outliner


def load_fonts():
    return Fonts(label=Outliner(LABEL_FONT), display=Outliner(DISPLAY_FONT))


class Plate:
    """One plate's drawing surface: collects CSS, defs and shapes, then renders a complete SVG."""

    def __init__(self, fonts, height, alt, width=WIDTH):
        self.palette = PALETTE
        self.width = width
        self.padding = NARROW_PADDING if width == NARROW_WIDTH else WIDE_PADDING
        self.fonts = fonts
        self.height = height
        self.alt = alt
        self.css = [self._base_css()]
        self.defs = []
        self.shapes = []
        self.glyph_defs = {}

    def _base_css(self):
        p = self.palette
        rules = []
        for name in ("ink", "muted", "bid", "ask"):
            rules.append(f".f-{name}{{fill:{p[name]}}}.s-{name}{{stroke:{p[name]};fill:none}}")
        rules.append(f".s-grid{{stroke:{p['grid']};fill:none}}")
        rules.append(".hair{stroke-width:1}.thin{stroke-width:1.4}.round{stroke-linecap:round;stroke-linejoin:round}")
        rules.append(self._beam_css())
        rules.append(REDUCED_MOTION)
        return "".join(rules)

    @property
    def panel_width(self):
        return self.width + 2 * self.padding

    @property
    def panel_height(self):
        return self.height + 2 * self.padding

    def _beam_css(self):
        skew_reach = math.ceil(self.panel_height * math.tan(math.radians(BEAM_SKEW_DEGREES)))
        travel = self.panel_width + BEAM_WIDTH + skew_reach
        phase = (zlib.crc32(self.alt.encode()) % 1000) / 1000
        return (
            f".beam{{animation:beam {BEAM_PERIOD_SECONDS}s cubic-bezier(.4,0,.2,1) {-phase * BEAM_PERIOD_SECONDS:.1f}s infinite}}"
            f"@keyframes beam{{0%{{transform:translateX(0)}}40%{{transform:translateX({travel}px)}}"
            f"100%{{transform:translateX({travel}px)}}}}"
        )

    def _atmosphere(self):
        """Defs and markup for the lit panel and the passing beam."""
        stops = "".join(f'<stop offset="{offset}" stop-color="{color}"/>' for offset, color in SPOTLIGHT)
        ink = self.palette["ink"]
        defs = (
            f'<radialGradient id="panel-light" cx=".5" cy=".5" r=".5">{stops}</radialGradient>'
            '<linearGradient id="beam-fade" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{ink}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{ink}" stop-opacity="{BEAM_PEAK_OPACITY}"/>'
            f'<stop offset="1" stop-color="{ink}" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="beam-rise" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#000"/><stop offset=".3" stop-color="#fff"/>'
            '<stop offset=".7" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<mask id="beam-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="{self.panel_width}" height="{self.panel_height}">'
            f'<rect width="{self.panel_width}" height="{self.panel_height}" fill="url(#beam-rise)"/></mask>'
        )
        # The mask fades the beam out before the top and bottom edges, so on GitHub's dark page,
        # where the panel rim matches the page, the beam shows no rectangular edge.
        beam = (
            f'<g mask="url(#beam-mask)"><g transform="skewX(-{BEAM_SKEW_DEGREES})">'
            f'<rect class="beam" x="{-BEAM_WIDTH}" width="{BEAM_WIDTH}" height="{self.panel_height}" fill="url(#beam-fade)"/></g></g>'
        )
        return defs, beam

    def style(self, css):
        self.css.append(css)

    def define(self, markup):
        self.defs.append(markup)

    def add(self, markup):
        self.shapes.append(markup)

    def text(self, classes, string, x, baseline, size, anchor="start", face="label", tracking=0.0, emerge=None):
        """Set a string as reused glyph outlines, so each distinct glyph is stored once per file.

        With emerge=(start, step) in seconds, each glyph gets an animation-delay that grows with its
        distance from the middle of the string, so a stylesheet rule on `use` can reveal it outward.
        """
        outliner = self.fonts.display if face == "display" else self.fonts.label
        cursor = x
        if anchor == "end":
            cursor -= outliner.width(string, size, tracking)
        elif anchor == "middle":
            cursor -= outliner.width(string, size, tracking) / 2
        scale = f"{size / GLYPH_EM:.5f}".rstrip("0")
        middle = (len(string) - 1) / 2
        uses = []
        for index, char in enumerate(string):
            if outliner.outline(char):
                glyph_id = f"{face[0]}{ord(char)}"
                self.glyph_defs[glyph_id] = outliner.outline(char)
                delay = f' style="animation-delay:{emerge[0] + emerge[1] * abs(index - middle):.2f}s"' if emerge else ""
                uses.append(
                    f'<use href="#{glyph_id}" transform="translate({number(cursor)} {number(baseline)}) scale({scale})"{delay}/>'
                )
            cursor += outliner.advance(char, size) + tracking
        self.shapes.append(f'<g class="{classes}">{"".join(uses)}</g>')

    def fit_size(self, string, max_width, max_size, face="label"):
        """The largest size up to max_size at which the string still fits max_width."""
        outliner = self.fonts.display if face == "display" else self.fonts.label
        return min(max_size, max_width * max_size / outliner.width(string, max_size))

    def fade_gradient(self, gradient_id, color_name, top_opacity):
        """Vertical gradient from the given colour at the top to transparent at the bottom."""
        color = self.palette[color_name]
        self.define(
            f'<linearGradient id="{gradient_id}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{color}" stop-opacity="{top_opacity}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>'
        )

    def glow_filter(self, filter_id="glow", radius=3.0):
        """A soft bloom behind strokes."""
        self.define(
            f'<filter id="{filter_id}" x="-5%" y="-20%" width="110%" height="140%">'
            f'<feGaussianBlur in="SourceGraphic" stdDeviation="{radius}" result="b"/>'
            f'<feComponentTransfer in="b" result="bb"><feFuncA type="linear" slope="{self.palette["glow"]}"/></feComponentTransfer>'
            '<feMerge><feMergeNode in="bb"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        )

    def arrow_markers(self):
        self.define("".join(
            f'<marker id="head-{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto"><path d="M1 1L9 5L1 9z" fill="{self.palette[name]}"/></marker>'
            for name in ("muted", "ask", "bid")
        ))

    def render(self):
        label = escape(self.alt, {'"': "&quot;"})
        glyphs = "".join(f'<path id="{glyph_id}" d="{d}"/>' for glyph_id, d in sorted(self.glyph_defs.items()))
        atmosphere_defs, beam = self._atmosphere()
        pad = self.padding
        width, panel_height = self.panel_width, self.panel_height
        height = panel_height + GUTTER
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-label="{label}">\n'
            f"<title>{label}</title>\n<style>{''.join(self.css)}</style>\n"
            f"<defs>{atmosphere_defs}{''.join(self.defs)}{glyphs}</defs>"
            f'<rect width="{width}" height="{panel_height}" rx="{PANEL_RADIUS}" fill="url(#panel-light)"/>'
            f'<g transform="translate({pad} {pad})">{"".join(self.shapes)}</g>{beam}\n</svg>\n'
        )
