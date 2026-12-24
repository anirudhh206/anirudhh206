"""Banner plate: a dark server corridor in one-point perspective, a lit doorway at its far end.

The name sits in the dark to the left. One sequence plays at load: the doorway ignites, the corridor
draws toward the viewer, the name appears letter by letter. After that only slow loops remain: a scan
line crossing the floor, the glow breathing, a few specks of dust.
"""
import random
from dataclasses import dataclass

from .kit import NARROW, PALETTE, WIDE, Plate, number

NAME_LINES = ("ANIRUDH", "VASHISTH")
SUBTITLE = "ENGINEERING / RESEARCH / SYSTEMS"
DESCRIPTOR = "Computational Systems · Security Engineering · Quantitative Methods · Artificial Intelligence"
HANDLE = "github.com/anirudhh206"
ALT = (
    "Anirudh Vashisth. Engineering, research, systems. Computational systems, security engineering, "
    "quantitative methods, artificial intelligence. A dark server corridor in perspective, lit by a "
    "crimson doorway at its far end."
)


@dataclass(frozen=True)
class Geometry:
    width: int
    height: int
    vanishing: tuple
    rail_spacing: int
    wall_distance: int
    name_x: int
    name_size: int
    name_baselines: tuple
    name_tracking: float
    subtitle_size: float
    subtitle_baseline: int
    subtitle_tracking: float
    descriptor_size: float
    mask_from: int
    mask_to: int
    door: tuple
    dust: int


WIDE_GEOMETRY = Geometry(
    width=WIDE, height=340, vanishing=(600, 152), rail_spacing=92, wall_distance=520, name_x=36,
    name_size=68, name_baselines=(128, 198), name_tracking=-0.5, subtitle_size=12, subtitle_baseline=240,
    subtitle_tracking=2.4, descriptor_size=10.5, mask_from=280, mask_to=520, door=(20, 52), dust=16,
)
NARROW_GEOMETRY = Geometry(
    width=NARROW, height=350, vanishing=(200, 222), rail_spacing=40, wall_distance=190, name_x=16,
    name_size=42, name_baselines=(70, 118), name_tracking=-0.3, subtitle_size=9.5, subtitle_baseline=150,
    subtitle_tracking=1.6, descriptor_size=9.5, mask_from=10, mask_to=110, door=(14, 38), dust=9,
)

DEPTH_STEP = 0.55
DEPTH_LINES = 14
WALL_LINES = 8


def depth_opacity(index):
    return max(0.1, 1 / (1 + 0.38 * index))


def floor_y(geo, z):
    return geo.vanishing[1] + (geo.height - geo.vanishing[1]) / z


def ceiling_y(geo, z):
    return geo.vanishing[1] - geo.vanishing[1] / z


def corridor_markup(geo):
    """Floor and ceiling rails, depth lines and wall posts, all converging on the vanishing point."""
    vx, vy = geo.vanishing
    parts = []
    for step in range(-9, 10):
        bottom_x = vx + step * geo.rail_spacing
        delay = number(0.5 + abs(step) * 0.07)
        for end_y, opacity in ((geo.height, 0.5), (0, 0.22)):
            parts.append(
                f'<path class="rail s-faint hair" pathLength="1" style="animation-delay:{delay}s;stroke-opacity:{opacity}" '
                f'd="M{vx} {vy} L{number(bottom_x)} {end_y}"/>'
            )
    for index in range(DEPTH_LINES):
        z = 1 + DEPTH_STEP * index
        delay = number(0.6 + (DEPTH_LINES - index) * 0.09)
        for y, scale in ((floor_y(geo, z), 0.6), (ceiling_y(geo, z), 0.28)):
            parts.append(
                f'<path class="depth s-faint hair" style="animation-delay:{delay}s;stroke-opacity:{depth_opacity(index) * scale:.2f}" '
                f'd="M0 {number(y)} H{geo.width}"/>'
            )
    for index in range(WALL_LINES):
        z = 1 + 0.9 * index
        for side in (-1, 1):
            x = vx + side * geo.wall_distance / z
            if 0 <= x <= geo.width:
                parts.append(
                    f'<path class="depth s-faint hair" style="animation-delay:{number(1.0 + index * 0.1)}s;stroke-opacity:{depth_opacity(index) * 0.55:.2f}" '
                    f'd="M{number(x)} {number(ceiling_y(geo, z))} V{number(floor_y(geo, z))}"/>'
                )
    return "".join(parts)


def dust_markup(geo, seed=2026):
    rng = random.Random(seed)
    vx = geo.vanishing[0]
    specks = []
    for _ in range(geo.dust):
        x = rng.uniform(vx - 260, vx + 210)
        y = rng.uniform(24, geo.height - 70)
        radius = rng.choice((0.8, 1.0, 1.3))
        duration = number(rng.uniform(13, 21))
        delay = number(-rng.uniform(0, 20))
        specks.append(
            f'<circle class="dust f-soft" cx="{number(x)}" cy="{number(y)}" r="{radius}" '
            f'style="animation-duration:{duration}s;animation-delay:{delay}s"/>'
        )
    return "".join(specks)


def define_light(plate, geo):
    vx, vy = geo.vanishing
    door_w, door_h = geo.door
    c = PALETTE
    plate.define(
        f'<radialGradient id="glow-wide" cx="{vx}" cy="{vy}" r="{geo.width * 0.5}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#FF5C6F" stop-opacity=".30"/><stop offset=".25" stop-color="{c["crimson"]}" stop-opacity=".17"/>'
        f'<stop offset="1" stop-color="{c["crimson"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="glow-core" cx="{vx}" cy="{vy}" r="{door_h * 2.2}" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#FF8A97" stop-opacity=".5"/><stop offset="1" stop-color="#FF5C6F" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="door" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{c["crimson"]}"/><stop offset=".5" stop-color="#FFC2C9"/><stop offset="1" stop-color="{c["crimson"]}"/></linearGradient>'
        f'<linearGradient id="streak" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#FF5C6F" stop-opacity=".22"/><stop offset="1" stop-color="{c["crimson"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="fade-x" gradientUnits="userSpaceOnUse" x1="{geo.mask_from}" y1="0" x2="{geo.mask_to}" y2="0">'
        '<stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>'
        f'<mask id="fade-left" maskUnits="userSpaceOnUse" x="0" y="0" width="{geo.width}" height="{geo.height}">'
        f'<rect width="{geo.width}" height="{geo.height}" fill="url(#fade-x)"/></mask>'
        f'<clipPath id="floor"><polygon points="{vx},{vy} {geo.width + 500},{geo.height} -500,{geo.height}"/></clipPath>'
        f'<radialGradient id="vignette" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="{c["void"]}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{c["void"]}" stop-opacity=".85"/></radialGradient>'
    )
    return door_w, door_h


def light_markup(geo):
    vx, vy = geo.vanishing
    door_w, door_h = geo.door
    streak_half = geo.width * 0.13
    return (
        f'<g class="glow-in"><rect class="glow" x="0" y="0" width="{geo.width}" height="{geo.height}" fill="url(#glow-wide)"/></g>'
        f'<polygon class="glow-in" points="{vx - door_w / 2},{vy + door_h / 2} {vx + door_w / 2},{vy + door_h / 2} '
        f'{vx + streak_half},{geo.height} {vx - streak_half},{geo.height}" fill="url(#streak)"/>'
        f'<g class="door-in"><rect x="{vx - door_w / 2}" y="{vy - door_h / 2}" width="{door_w}" height="{door_h}" fill="url(#door)"/>'
        f'<rect x="0" y="0" width="{geo.width}" height="{geo.height}" fill="url(#glow-core)"/></g>'
    )


def build_banner(fonts, geo):
    plate = Plate(fonts, geo.width, ALT, dotted=False)
    define_light(plate, geo)
    vy = geo.vanishing[1]
    scan_travel = geo.height - vy
    plate.style(
        ".rail{stroke-dasharray:1;animation:draw 2.4s cubic-bezier(.2,.7,.2,1) both}"
        ".depth{animation:rise 1.6s ease-out both}"
        ".glow-in{animation:rise 3.4s ease-out .2s both}"
        ".glow{transform-box:fill-box;transform-origin:center;animation:breathe 9s ease-in-out 3.6s infinite}"
        ".door-in{animation:rise 2.4s ease-out .1s both}"
        ".name use{animation:rise 1.2s ease-out both}"
        ".sub{animation:rise 1.6s ease-out 2.9s both}"
        ".meta{animation:rise 1.6s ease-out 3.5s both}"
        f".scan{{opacity:0;animation:scan 10s cubic-bezier(.55,0,.9,.6) 5s infinite}}"
        ".dust{opacity:0;animation:drift 16s ease-in-out infinite}"
        "@keyframes breathe{0%,100%{opacity:.78}50%{opacity:1}}"
        f"@keyframes scan{{0%{{transform:translateY(0);opacity:0}}12%{{opacity:.55}}80%{{opacity:.4}}"
        f"100%{{transform:translateY({scan_travel}px);opacity:0}}}}"
        "@keyframes drift{0%{transform:translate(0,0);opacity:0}25%{opacity:.5}75%{opacity:.35}"
        "100%{transform:translate(12px,-26px);opacity:0}}"
    )
    plate.add(f'<g mask="url(#fade-left)">{corridor_markup(geo)}</g>')
    plate.add(light_markup(geo))
    plate.add(
        f'<g clip-path="url(#floor)"><rect class="scan f-signal" x="-500" y="{vy}" width="{geo.width + 1000}" height="1.4"/></g>'
    )
    plate.add(f'<g mask="url(#fade-left)">{dust_markup(geo)}</g>')
    plate.add(f'<rect width="{geo.width}" height="{geo.height}" fill="url(#vignette)"/>')

    index_offset = 0
    for line, baseline in zip(NAME_LINES, geo.name_baselines):
        plate.text(
            "name f-ink", line, geo.name_x, baseline, geo.name_size, "title", tracking=geo.name_tracking,
            emerge=(1.3 + 0.055 * index_offset, 0.055),
        )
        index_offset += len(line)
    plate.text("sub f-soft", SUBTITLE, geo.name_x + 2, geo.subtitle_baseline, geo.subtitle_size, "label", tracking=geo.subtitle_tracking)

    margin = geo.name_x
    lines = plate.wrap(DESCRIPTOR, geo.width - 2 * margin, geo.descriptor_size, "mono")
    leading = geo.descriptor_size * 1.6
    bar_height = int(len(lines) * leading + 26)
    bar_top = geo.height - bar_height
    plate.add(
        f'<g class="meta"><rect y="{bar_top}" width="{geo.width}" height="{bar_height}" fill="{PALETTE["void"]}" fill-opacity=".84"/>'
        f'<path class="s-rule hair" d="M0 {bar_top} H{geo.width}"/><path class="s-crimson" style="stroke-width:2" d="M{margin} {bar_top} h36"/></g>'
    )
    baseline = bar_top + 24
    for line in lines:
        plate.text("meta f-soft", line, margin, baseline, geo.descriptor_size, "mono")
        baseline += leading
    if not plate.narrow:
        plate.text("meta f-soft", HANDLE, geo.width - margin, bar_top + 24, geo.descriptor_size, "mono", "end")
    return plate.render(geo.height)


def build(fonts, width):
    return build_banner(fonts, NARROW_GEOMETRY if width == NARROW else WIDE_GEOMETRY)
