"""Timeline plate: when each project was built, from the repositories' own dates.

Bars run from a repository's creation to its last push (GitHub API, created_at and pushed_at).
Auron has no public repository, so it is a mark at the June 2026 devnet run its README reports.
The agave mark is the merge date of pull request 15056. Colour groups the work the way the
README sections do: on-chain in teal, quant and ML in ink, agents in grey.
"""
from datetime import date

from .kit import NARROW_WIDTH, Plate, number

HEIGHT = 322
AXIS_START, AXIS_END = date(2025, 10, 1), date(2026, 10, 31)
LABEL_X, PLOT_LEFT, PLOT_RIGHT = 24, 196, 806
ROW_TOP, ROW_PITCH = 52, 22
MIN_BAR = 5
# (name, start, end, group); a start equal to end draws a mark instead of a bar. Auron and agave
# are known only to the month, so their marks sit mid-month.
PROJECTS = [
    ("Cognify", date(2025, 10, 30), date(2026, 6, 13), "agents"),
    ("ClimateOS", date(2026, 2, 8), date(2026, 2, 8), "quant"),
    ("Traction Control", date(2026, 2, 19), date(2026, 2, 20), "agents"),
    ("Xypher", date(2026, 2, 26), date(2026, 4, 28), "chain"),
    ("Cortex", date(2026, 3, 19), date(2026, 3, 23), "chain"),
    ("Auron", date(2026, 6, 15), date(2026, 6, 15), "chain"),
    ("Solana Native Dev", date(2026, 7, 9), date(2026, 9, 11), "chain"),
    ("Numerai model", date(2026, 8, 1), date(2026, 9, 5), "quant"),
    ("Ashlar", date(2026, 8, 9), date(2026, 8, 17), "chain"),
    ("agave, merged", date(2026, 9, 15), date(2026, 9, 15), "chain"),
]
GROUP_CLASS = {"chain": "bid", "quant": "ink", "agents": "muted"}
GROUP_NAME = {"chain": "on-chain", "quant": "quant and ML", "agents": "agents"}
QUARTER_STARTS = [date(2025, 10, 1), date(2026, 1, 1), date(2026, 4, 1), date(2026, 7, 1), date(2026, 10, 1)]
QUARTER_LABELS = ["Oct 2025", "Jan 2026", "Apr", "Jul", "Oct"]
ALT = ("Timeline from October 2025 to October 2026. On-chain: Xypher, Cortex, Auron, Solana Native Dev, "
       "Ashlar and a merged agave pull request. Quant and ML: ClimateOS and the Numerai model. "
       "Agents: Cognify and Traction Control.")


def x_at(day, left=PLOT_LEFT, right=PLOT_RIGHT):
    span = (AXIS_END - AXIS_START).days
    return left + (right - left) * (day - AXIS_START).days / span


def build(theme, fonts):
    plate = Plate(theme, fonts, HEIGHT, ALT)
    plate.style(f".halo{{fill:none;stroke:{plate.palette['bid']};stroke-opacity:.4;stroke-width:1.4}}")
    bottom = ROW_TOP + len(PROJECTS) * ROW_PITCH

    for start, label in zip(QUARTER_STARTS, QUARTER_LABELS):
        x = number(x_at(start))
        plate.add(f'<path class="s-grid hair" stroke-dasharray="2 4" d="M{x} {ROW_TOP - 14} V{bottom - 6}"/>')
        plate.text("f-muted", label, x_at(start) + 6, ROW_TOP - 22, 11)

    for index, (name, start, end, group) in enumerate(PROJECTS):
        y = ROW_TOP + index * ROW_PITCH + 10
        tone = GROUP_CLASS[group]
        plate.add(f'<path class="s-grid hair" stroke-opacity=".5" d="M{PLOT_LEFT} {y} H{PLOT_RIGHT}"/>')
        plate.text("f-ink", name, LABEL_X, y + 5, 18, face="display")
        left, right = x_at(start), x_at(end)
        if start == end:
            plate.add(f'<circle class="f-{tone}" cx="{number(left)}" cy="{y}" r="4.5"/>')
            if name.startswith("agave"):
                plate.add(f'<circle class="halo" cx="{number(left)}" cy="{y}" r="9"/>')
            continue
        width = max(right - left, MIN_BAR)
        plate.add(f'<rect class="f-{tone}" fill-opacity=".9" x="{number(left)}" y="{y - 4.5}" width="{number(width)}" height="9" rx="1.5"/>')

    plate.add(f'<path class="s-grid hair" d="M{PLOT_LEFT} {bottom - 6} H{PLOT_RIGHT}"/>')
    legend_x = LABEL_X
    for group in ("chain", "quant", "agents"):
        plate.add(f'<rect class="f-{GROUP_CLASS[group]}" x="{legend_x}" y="{HEIGHT - 21}" width="8" height="8" rx="1"/>')
        plate.text("f-muted", GROUP_NAME[group], legend_x + 14, HEIGHT - 13, 11)
        legend_x += 24 + int(plate.fonts.label.width(GROUP_NAME[group], 11))
    return plate.render()


NARROW_HEIGHT = 476
NARROW_LEFT, NARROW_RIGHT = 8, NARROW_WIDTH - 8
NARROW_ROW_TOP, NARROW_ROW_PITCH = 52, 38


def build_narrow(theme, fonts):
    """Names above their bars, so the whole 304 px width is spent on time."""
    plate = Plate(theme, fonts, NARROW_HEIGHT, ALT, NARROW_WIDTH)
    plate.style(f".halo{{fill:none;stroke:{plate.palette['bid']};stroke-opacity:.4;stroke-width:1.4}}")
    bottom = NARROW_ROW_TOP + len(PROJECTS) * NARROW_ROW_PITCH

    def at(day):
        return x_at(day, NARROW_LEFT, NARROW_RIGHT)

    for start, label in zip(QUARTER_STARTS, QUARTER_LABELS):
        x = number(at(start))
        plate.add(f'<path class="s-grid hair" stroke-dasharray="2 4" d="M{x} {NARROW_ROW_TOP - 18} V{bottom - 8}"/>')
        plate.text("f-muted", label, at(start) + 4, NARROW_ROW_TOP - 24, 10)

    for index, (name, start, end, group) in enumerate(PROJECTS):
        y = NARROW_ROW_TOP + index * NARROW_ROW_PITCH
        tone = GROUP_CLASS[group]
        plate.text("f-ink", name, NARROW_LEFT, y, 17, face="display")
        bar_y = y + 10
        left, right = at(start), at(end)
        if start == end:
            plate.add(f'<circle class="f-{tone}" cx="{number(left)}" cy="{bar_y}" r="4.5"/>')
            if name.startswith("agave"):
                plate.add(f'<circle class="halo" cx="{number(left)}" cy="{bar_y}" r="9"/>')
            continue
        plate.add(f'<rect class="f-{tone}" fill-opacity=".9" x="{number(left)}" y="{bar_y - 4.5}" '
                  f'width="{number(max(right - left, MIN_BAR))}" height="9" rx="1.5"/>')

    plate.add(f'<path class="s-grid hair" d="M{NARROW_LEFT} {bottom - 8} H{NARROW_RIGHT}"/>')
    legend_x = NARROW_LEFT
    for group in ("chain", "quant", "agents"):
        plate.add(f'<rect class="f-{GROUP_CLASS[group]}" x="{legend_x}" y="{NARROW_HEIGHT - 21}" width="8" height="8" rx="1"/>')
        plate.text("f-muted", GROUP_NAME[group], legend_x + 14, NARROW_HEIGHT - 13, 11)
        legend_x += 24 + int(plate.fonts.label.width(GROUP_NAME[group], 11))
    return plate.render()
