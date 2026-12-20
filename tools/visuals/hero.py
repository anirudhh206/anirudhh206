"""Hero plate: an order-book depth chart with the name and one line of positioning.

The book is a schematic, a seeded random book shaped to hold the name, not market data.
Bids are teal on the left, asks rust on the right, rising away from the mid price. The wide plate
sets the line in the chart's valley; the phone plate stacks name, line and chart because on a phone
the hero is nearly the only part of the README above the fold.
"""
import math
import random
from dataclasses import dataclass
from itertools import accumulate

from .kit import NARROW_WIDTH, WIDTH, Plate, number

NAME = "Anirudh Vashisth"
LINES = ("I write Rust and TypeScript for Solana,", "and Python for quantitative and ML work.")
ALT = (f"{NAME}. I write Rust and TypeScript for Solana, and Python for quantitative and ML work. "
       "An order book depth chart frames the name: bids in teal on the left, asks in rust on the "
       "right, rising away from the mid price.")


@dataclass(frozen=True)
class Geometry:
    width: int
    height: int
    step: float
    levels: int
    spread: float
    baseline: int
    chart_top: int
    name_size: float
    name_baseline: int
    name_tracking: float
    line_size: float
    line_baselines: tuple
    pulses: int
    stroke: float
    axis: tuple
    caption_size: int
    caption_y: int
    glow_radius: float
    midline: bool

    @property
    def mid_x(self):
        return self.width / 2

    @property
    def chart_height(self):
        return self.baseline - self.chart_top


WIDE = Geometry(
    width=WIDTH, height=300, step=7, levels=56, spread=12, baseline=262, chart_top=44,
    name_size=66, name_baseline=120, name_tracking=-0.7, line_size=17, line_baselines=(166, 190),
    pulses=14, stroke=1.8,
    axis=((-50, "-50 bp"), (-25, "-25 bp"), (0, "mid"), (25, "+25 bp"), (50, "+50 bp")),
    caption_size=11, caption_y=32, glow_radius=3.2, midline=True,
)
NARROW = Geometry(
    width=NARROW_WIDTH, height=238, step=4, levels=36, spread=8, baseline=208, chart_top=132,
    name_size=36, name_baseline=50, name_tracking=-0.4, line_size=14.5, line_baselines=(84, 104),
    pulses=7, stroke=1.4,
    axis=((-25, "-25 bp"), (0, "mid"), (25, "+25 bp")),
    caption_size=10, caption_y=124, glow_radius=2.2, midline=False,
)


def cumulative_depth(seed, levels):
    """Cumulative resting size per price level, growing away from the mid price."""
    rng = random.Random(seed)
    sizes = []
    for level in range(levels):
        size = math.exp(rng.gauss(0, 0.55)) * (0.55 + 0.9 * level / levels)
        if rng.random() < 0.1:
            size *= 3.8  # a wall: one large resting order
        sizes.append(size)
    return list(accumulate(sizes))


def depth_heights(cumulative, scale_max, geo):
    # Exponent above 1 keeps the book shallow near the mid price, so the valley stays wide
    # enough at the top to hold the name and the line beneath it.
    return [geo.chart_height * (value / scale_max) ** 1.4 for value in cumulative]


def staircase(heights, side, geo):
    """Points of the depth curve, stepping outward from the mid price (side is -1 or +1)."""
    edge = geo.mid_x + side * geo.spread / 2
    points = [(edge, geo.baseline)]
    for level, height in enumerate(heights):
        left = edge + side * level * geo.step
        right = edge + side * (level + 1) * geo.step
        points += [(left, geo.baseline - height), (right, geo.baseline - height)]
    points.append((points[-1][0], geo.baseline))
    return points


def path_from(points, close=False):
    commands = "M" + " L".join(f"{number(x)} {number(y)}" for x, y in points)
    return commands + (" Z" if close else "")


def level_column_x(level, side, geo):
    return geo.mid_x + side * (geo.spread / 2 + level * geo.step + geo.step / 2)


def pulse_bars(heights, side, seed, geo):
    """Columns that light up now and then, like resting orders being placed."""
    rng = random.Random(seed)
    levels = sorted(rng.sample(range(3, geo.levels), geo.pulses))
    bars = []
    for level in levels:
        x = number(level_column_x(level, side, geo))
        top = number(geo.baseline - heights[level])
        delay = number(3.0 + rng.random() * 9.0)
        bars.append(f'<path d="M{x} {geo.baseline} V{top}" style="animation-delay:{delay}s"/>')
    return "".join(bars)


def side_markup(css_class, heights, side, ghost_heights, pulse_seed, glow, geo):
    curve = staircase(heights, side, geo)
    ghost = staircase(ghost_heights, side, geo)
    ticks = "".join(
        f"M{number(level_column_x(i, side, geo))} {geo.baseline} V{number(geo.baseline - h)}"
        for i, h in enumerate(heights)
    )
    glow_attr = ' filter="url(#glow)"' if glow else ""
    return (
        f'<path class="ghost" d="{path_from(ghost[1:-1])}"/>'
        f'<path class="tick s-{css_class}" d="{ticks}"/>'
        f'<path class="area" fill="url(#g-{css_class})" d="{path_from(curve, close=True)}"/>'
        f'<g class="pulse s-{css_class}">{pulse_bars(heights, side, pulse_seed, geo)}</g>'
        f'<path class="line s-{css_class} round" pathLength="1"{glow_attr} d="{path_from(curve[:-1])}"/>'
    )


def build_plate(theme, fonts, geo):
    plate = Plate(theme, fonts, geo.height, ALT, geo.width)
    p = plate.palette
    top_opacity = 0.42 if theme == "dark" else 0.34
    plate.fade_gradient("g-bid", "bid", top_opacity)
    plate.fade_gradient("g-ask", "ask", top_opacity)
    plate.glow_filter(radius=geo.glow_radius)
    plate.style(
        f".line{{stroke-width:{geo.stroke};stroke-dasharray:1;animation:draw 2.4s cubic-bezier(.22,.7,.1,1) both}}"
        ".area{animation:rise 1.6s ease-out .9s both}"
        ".tick{stroke-opacity:.30;stroke-width:.7}"
        f".ghost{{fill:none;stroke:{p['ink']};stroke-opacity:.15;stroke-width:1}}"
        f".pulse path{{stroke-width:{geo.step - 1.6};opacity:0;animation:order 7s ease-in-out infinite}}"
        f".grid{{stroke:{p['grid']};stroke-width:1;stroke-dasharray:2 5;opacity:.9}}"
        f".midline{{stroke:{p['muted']};stroke-width:1;stroke-dasharray:2 4}}"
        ".name{animation:rise 1.4s ease-out 1s both}"
        ".caption{animation:rise 1.2s ease-out 1.5s both}"
        ".ring{opacity:0;transform-box:fill-box;transform-origin:center;animation:ping 4.2s ease-out 3.2s infinite}"
        "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
        "@keyframes rise{from{opacity:0}to{opacity:1}}"
        "@keyframes order{0%,100%{opacity:0}9%{opacity:.5}26%{opacity:0}}"
        "@keyframes ping{0%{opacity:.6;transform:scale(.4)}100%{opacity:0;transform:scale(2.6)}}"
    )
    bids, asks = cumulative_depth(15056, geo.levels), cumulative_depth(412, geo.levels)
    ghost_bids, ghost_asks = cumulative_depth(7, geo.levels), cumulative_depth(8, geo.levels)
    scale_max = max(bids[-1], asks[-1], ghost_bids[-1], ghost_asks[-1])
    glow = bool(p["glow"])
    mid = geo.mid_x

    for fraction in (0.25, 0.5, 0.75):
        y = number(geo.baseline - geo.chart_height * fraction)
        plate.add(f'<path class="grid" d="M8 {y} H{geo.width - 8}"/>')
    if geo.midline:
        plate.add(f'<path class="midline" d="M{number(mid)} {geo.line_baselines[-1] + 16} V{geo.baseline}"/>')
    plate.text("name f-ink", NAME, mid, geo.name_baseline, geo.name_size, "middle", "display", geo.name_tracking)
    for line, baseline in zip(LINES, geo.line_baselines):
        plate.text("caption f-muted", line, mid, baseline, geo.line_size, "middle", "display")
    plate.add(side_markup("bid", depth_heights(bids, scale_max, geo), -1, depth_heights(ghost_bids, scale_max, geo), 3, glow, geo))
    plate.add(side_markup("ask", depth_heights(asks, scale_max, geo), +1, depth_heights(ghost_asks, scale_max, geo), 5, glow, geo))
    plate.add(f'<path class="s-grid hair" d="M8 {geo.baseline} H{geo.width - 8}"/>')
    plate.add(f'<circle class="f-ink" cx="{number(mid)}" cy="{geo.baseline}" r="2.6"/>')
    plate.add(f'<circle class="ring s-ink hair" cx="{number(mid)}" cy="{geo.baseline}" r="9"/>')

    for offset, text in geo.axis:
        x = mid + offset * geo.step
        plate.add(f'<path class="caption s-muted hair" d="M{number(x)} {geo.baseline} v6"/>')
        plate.text("caption f-muted", text, x, geo.baseline + 24, geo.caption_size, "middle")
    reach = geo.spread / 2 + geo.levels * geo.step
    plate.text("caption f-bid", "bids", mid - reach, geo.caption_y, geo.caption_size + 1)
    plate.text("caption f-ask", "asks", mid + reach, geo.caption_y, geo.caption_size + 1, "end")
    return plate.render()


def build(theme, fonts):
    return build_plate(theme, fonts, WIDE)


def build_narrow(theme, fonts):
    return build_plate(theme, fonts, NARROW)
