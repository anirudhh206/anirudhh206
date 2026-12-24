"""Activity plate: the real contribution calendar as a crimson heat grid, plus the language mix.

Reads data/activity.json, written by tools/fetch_activity.py. Nothing here is estimated: the grid
cells are GitHub's own daily levels and the language shares are bytes of code in the owner's
public, non-fork repositories.
"""
import json
from datetime import date, timedelta

from .kit import PALETTE, ROOT, Plate, number

DATA = ROOT / "data" / "activity.json"
LEVEL_FILL = ("f-raised", "f-level1", "f-level2", "f-level3", "f-level4")
LEVEL_COLORS = (PALETTE["raised"], "#3B151C", PALETTE["ember"], PALETTE["crimson"], PALETTE["signal"])
LANGUAGE_COLORS = (PALETTE["crimson"], "#8A2330", "#6A4046", PALETTE["faint"], "#4A4F5A")
WEEKDAY_LABELS = {1: "Mon", 3: "Wed", 5: "Fri"}
MIN_MONTH_LABEL_GAP = 28


def load():
    if not DATA.exists():
        raise FileNotFoundError(f"{DATA} is missing; run python tools/fetch_activity.py first")
    return json.loads(DATA.read_text(encoding="utf-8"))


def long_date(day):
    return f"{day.day} {day.strftime('%b').upper()} {day.year}"


def grid_position(day, first_sunday):
    """Column (week) and row (Sunday = 0) of a day in GitHub's calendar layout."""
    return (day - first_sunday).days // 7, (day.weekday() + 1) % 7


def month_labels(days, first_sunday, pitch):
    labels, last_x, last_month = [], -1e9, None
    for column in range(0, (days[-1] - first_sunday).days // 7 + 1):
        sunday = first_sunday + timedelta(weeks=column)
        if sunday.month != last_month:
            x = column * pitch
            if x - last_x >= MIN_MONTH_LABEL_GAP:
                labels.append((x, sunday.strftime("%b")))
                last_x = x
            last_month = sunday.month
    return labels


def busiest_month(rows):
    totals = {}
    for iso, _, count in rows:
        key = iso[:7]
        totals[key] = totals.get(key, 0) + count
    key = max(totals, key=totals.get)
    return date.fromisoformat(key + "-01").strftime("%B %Y"), totals[key]


def build(fonts, width):
    data = load()
    rows = data["days"]
    days = [date.fromisoformat(iso) for iso, _, _ in rows]
    first_sunday = days[0] - timedelta(days=(days[0].weekday() + 1) % 7)
    weeks = (days[-1] - first_sunday).days // 7 + 1
    month, month_total = busiest_month(rows)
    language_total = sum(size for _, size in data["languages"])
    shares = [(name, 100 * size / language_total) for name, size in data["languages"]]
    alt = (
        f"Contribution activity from {long_date(days[0]).title()} to {long_date(days[-1]).title()}: "
        f"{data['total']} contributions, the most in {month} with {month_total}. "
        "Code by language in public repositories: " + ", ".join(f"{name} {share:.0f}%" for name, share in shares) + "."
    )
    plate = Plate(fonts, width, alt)
    m = plate.margin
    plate.style("".join(f".f-level{i}{{fill:{c}}}" for i, c in enumerate(LEVEL_COLORS) if i))
    plate.header("ACTIVITY", f"{long_date(days[0])} TO {long_date(days[-1])}")

    plate.text("f-ink", str(data["total"]), m, 104 if not plate.narrow else 100, 40 if not plate.narrow else 32, "title", tracking=-0.5)
    count_width = plate.measure(str(data["total"]), 40 if not plate.narrow else 32, "title", -0.5)
    plate.text("f-soft", "contributions in the last year", m + count_width + 14, 104 if not plate.narrow else 100, 13, "body")

    left = 0 if plate.narrow else 30
    pitch = (plate.content_width - left) / weeks
    cell = pitch - (1.2 if plate.narrow else 3)
    grid_x, grid_y = m + left, 148
    for x, label in month_labels(days, first_sunday, pitch):
        plate.text("f-soft", label, grid_x + x, grid_y - 8, 9, "mono")
    if not plate.narrow:
        for row, label in WEEKDAY_LABELS.items():
            plate.text("f-soft", label, m, grid_y + row * pitch + cell - 1, 9, "mono")
    cells = []
    for day, (_, level, _) in zip(days, rows):
        column, row = grid_position(day, first_sunday)
        cells.append(
            f'<rect class="{LEVEL_FILL[level]}" x="{number(grid_x + column * pitch)}" y="{number(grid_y + row * pitch)}" '
            f'width="{number(cell)}" height="{number(cell)}"/>'
        )
    plate.add("".join(cells))
    grid_bottom = grid_y + 7 * pitch

    sweep_width = 110
    travel = plate.content_width - left + sweep_width
    plate.define(
        f'<clipPath id="grid-clip"><rect x="{number(grid_x)}" y="{number(grid_y)}" width="{number(weeks * pitch)}" height="{number(7 * pitch)}"/></clipPath>'
        '<linearGradient id="sweep-fade" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{PALETTE["signal"]}" stop-opacity="0"/><stop offset=".5" stop-color="{PALETTE["signal"]}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{PALETTE["signal"]}" stop-opacity="0"/></linearGradient>'
    )
    plate.style(
        f"@keyframes sweep{{0%{{transform:translateX(0)}}45%{{transform:translateX({number(travel)}px)}}100%{{transform:translateX({number(travel)}px)}}}}"
        ".sweep{animation:sweep 16s cubic-bezier(.4,0,.2,1) infinite}"
    )
    plate.add(
        f'<g clip-path="url(#grid-clip)"><rect class="sweep" x="{number(grid_x - sweep_width)}" y="{number(grid_y)}" '
        f'width="{sweep_width}" height="{number(7 * pitch)}" fill="url(#sweep-fade)"/></g>'
    )

    legend_y = grid_bottom + 24
    less_width, more_width = plate.measure("Less", 9, "mono"), plate.measure("More", 9, "mono")
    legend_x = plate.width - m - (less_width + 8 + 5 * 14 + more_width)
    plate.text("f-soft", "Less", legend_x, legend_y, 9, "mono")
    legend_x += less_width + 8
    for level in range(5):
        plate.add(f'<rect class="{LEVEL_FILL[level]}" x="{number(legend_x)}" y="{number(legend_y - 9)}" width="10" height="10"/>')
        legend_x += 14
    plate.text("f-soft", "More", legend_x, legend_y, 9, "mono")

    lang_y = legend_y + 38
    plate.text("f-soft", "CODE BY LANGUAGE, OWN PUBLIC REPOSITORIES", m, lang_y, 9.5, "label", tracking=1)
    bar_y, x = lang_y + 12, float(m)
    for index, (name, share) in enumerate(shares):
        segment = plate.content_width * share / 100
        plate.add(f'<rect fill="{LANGUAGE_COLORS[index]}" x="{number(x)}" y="{bar_y}" width="{number(max(segment - 2, 1))}" height="8"/>')
        x += segment
    legend_x, line_y = float(m), bar_y + 28
    for index, (name, share) in enumerate(shares):
        text = f"{name} {share:.0f}%"
        item_width = plate.measure(text, 10.5, "mono") + 18
        if legend_x + item_width > plate.width - m:
            legend_x, line_y = float(m), line_y + 18
        plate.add(f'<rect fill="{LANGUAGE_COLORS[index]}" x="{number(legend_x)}" y="{number(line_y - 8)}" width="8" height="8"/>')
        plate.text("f-ink", text, legend_x + 14, line_y, 10.5, "mono")
        legend_x += item_width + 14
    return plate.render(int(line_y + 22))
