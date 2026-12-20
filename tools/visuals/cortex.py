"""Cortex plate: what a wallet's reputation score unlocks, band by band.

Bands, required margin and maximum credit come from Cortex's README table (protocol design
parameters, not measured results). Each curve is scaled to its own range and labelled with its
real values, so the two are read by their labels, not against a shared axis.
"""
from .kit import NARROW_WIDTH, Plate, number

HEIGHT = 262
BANDS = ["0 to 20", "21 to 40", "41 to 60", "61 to 80", "81 to 100"]
MARGIN_PERCENT = [20, 16, 12, 8, 5]
CREDIT_DOLLARS = [0, 1_000, 5_000, 20_000, 50_000]
LEFT, RIGHT, BASELINE, TOP = 40, 790, 206, 64
BAND_W = (RIGHT - LEFT) / len(BANDS)
CHART_H = BASELINE - TOP
ALT = ("Cortex: as a wallet's reputation score rises from the 0 to 20 band to the 81 to 100 band, "
       "required margin falls from 20% to 5% and maximum credit rises from $0 to $50,000.")


def band_x(index):
    return LEFT + index * BAND_W


def steps(values, scale_max):
    """Staircase points across the bands for values drawn against their own scale."""
    points = []
    for index, value in enumerate(values):
        y = BASELINE - CHART_H * value / scale_max
        points += [(band_x(index), y), (band_x(index + 1), y)]
    return points


def path_through(points):
    return "M" + " L".join(f"{number(x)} {number(y)}" for x, y in points)


def build(theme, fonts):
    plate = Plate(theme, fonts, HEIGHT, ALT)
    plate.fade_gradient("g-bid", "bid", 0.4)
    credit_steps = steps(CREDIT_DOLLARS, 50_000)
    margin_steps = steps(MARGIN_PERCENT, 24)

    plate.add(f'<path d="{path_through(credit_steps)} L{RIGHT} {BASELINE} L{LEFT} {BASELINE} Z" fill="url(#g-bid)"/>')
    plate.add(f'<path class="s-bid thin round" d="{path_through(credit_steps)}"/>')
    plate.add(f'<path class="s-ask thin round" d="{path_through(margin_steps)}"/>')
    plate.add(f'<path class="s-grid hair" d="M{LEFT} {BASELINE} H{RIGHT}"/>')

    for index, (band, margin, credit) in enumerate(zip(BANDS, MARGIN_PERCENT, CREDIT_DOLLARS)):
        centre = band_x(index) + BAND_W / 2
        if index:
            plate.add(f'<path class="s-grid hair" stroke-dasharray="2 4" d="M{number(band_x(index))} {TOP - 14} V{BASELINE + 6}"/>')
        margin_y = BASELINE - CHART_H * margin / 24
        credit_y = BASELINE - CHART_H * credit / 50_000
        credit_label = "$0" if credit == 0 else f"${credit:,}"
        # The higher curve is labelled above its line and the lower one below its line, so the
        # two labels never meet. A line resting on the axis keeps its label above.
        (upper_tone, upper_label, upper_y), (lower_tone, lower_label, lower_y) = sorted(
            [("f-ask", f"{margin}%", margin_y), ("f-bid", credit_label, credit_y)], key=lambda item: item[2]
        )
        plate.text(upper_tone, upper_label, centre, upper_y - 10, 13, "middle")
        below = lower_y + 20 if lower_y + 20 < BASELINE - 6 else lower_y - 10
        plate.text(lower_tone, lower_label, centre, below, 13, "middle")
        plate.text("f-muted", band, centre, BASELINE + 26, 12, "middle")

    plate.text("f-muted", "reputation score", LEFT, HEIGHT - 12, 11)
    plate.text("f-ask", "margin required", LEFT, 26, 12)
    plate.text("f-bid", "maximum credit", LEFT, 44, 12)
    return plate.render()


NARROW_HEIGHT = 330
NARROW_BARS_X, NARROW_BARS_W, NARROW_ROW_TOP, NARROW_ROW_PITCH = 84, 116, 92, 50


def build_narrow(theme, fonts):
    """The same bands as horizontal bars: margin shrinks and credit grows down the page."""
    plate = Plate(theme, fonts, NARROW_HEIGHT, ALT, NARROW_WIDTH)
    plate.text("f-ask", "margin required", NARROW_BARS_X, 22, 11)
    plate.text("f-bid", "maximum credit", NARROW_BARS_X, 40, 11)
    plate.text("f-muted", "reputation score", 8, 66, 11)
    for index, (band, margin, credit) in enumerate(zip(BANDS, MARGIN_PERCENT, CREDIT_DOLLARS)):
        y = NARROW_ROW_TOP + index * NARROW_ROW_PITCH
        plate.add(f'<path class="s-grid hair" d="M8 {y - 24} H{NARROW_WIDTH - 8}"/>')
        plate.text("f-muted", band, 8, y + 4, 12)
        margin_width = NARROW_BARS_W * margin / 20
        plate.add(f'<rect class="f-ask" fill-opacity=".85" x="{NARROW_BARS_X}" y="{y - 14}" width="{number(margin_width)}" height="8" rx="1"/>')
        plate.text("f-ask", f"{margin}%", NARROW_BARS_X + margin_width + 8, y - 6, 11)
        credit_width = NARROW_BARS_W * credit / 50_000
        if credit:
            plate.add(f'<rect class="f-bid" fill-opacity=".85" x="{NARROW_BARS_X}" y="{y + 2}" width="{number(credit_width)}" height="8" rx="1"/>')
        else:
            plate.add(f'<path class="s-bid thin" d="M{NARROW_BARS_X} {y + 2} v8"/>')
        plate.text("f-bid", "$0" if not credit else f"${credit:,}", NARROW_BARS_X + credit_width + 8, y + 10, 11)
    return plate.render()
