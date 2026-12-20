"""Numerai plate: two results from the model's own baseline log.

Left: real Alpha (Numerai's published scoring code, 150 most recent validation eras) for three
candidate models. Right: why a 1-era embargo leaked. A 60-day target on weekly eras overlaps
about 8.6 eras of labels, so cross-validation now leaves a 9-era gap.
"""
from .kit import NARROW_WIDTH, Plate, number

HEIGHT = 250
ALPHA_ROWS = [
    ("single model", 0.003187),
    ("5 seeds, plain bagging", 0.003207),
    ("3 seeds, liquidity weighted", 0.004152),
]
ALPHA_MAX = 0.0044
ALPHA_X, ALPHA_W, ALPHA_TOP, ALPHA_PITCH = 24, 290, 78, 54
ERA_X, ERA_PITCH, ERA_COUNT, ERA_SIZE = 470, 9.4, 38, 7.4
TEST_START, EMBARGO_ERAS, OVERLAP_ERAS = 30, 9, 8
ALT = ("Numerai Signals model. Left: real Alpha on the 150 most recent validation eras for a single "
       "model, plain bagging and a liquidity-weighted ensemble (0.003187, 0.003207, 0.004152). "
       "Right: widening the cross-validation embargo from 1 era to 9 removed label overlap.")


def era_x(index):
    return ERA_X + index * ERA_PITCH


def era_row(plate, y, kinds):
    for index, kind in enumerate(kinds):
        x, size = number(era_x(index)), number(ERA_SIZE)
        if kind == "embargo":
            plate.add(f'<rect class="s-muted hair" stroke-dasharray="1.5 1.5" x="{x}" y="{y}" width="{size}" height="{size}"/>')
        else:
            plate.add(f'<rect class="f-{kind}" x="{x}" y="{y}" width="{size}" height="{size}"/>')


def alpha_panel(plate):
    plate.text("f-ink", "Training for what is scored", ALPHA_X, 32, 24, face="display")
    plate.text("f-muted", "real Alpha, 150 most recent eras", ALPHA_X, 52, 11)
    for index, (label, value) in enumerate(ALPHA_ROWS):
        y = ALPHA_TOP + index * ALPHA_PITCH
        winner = index == len(ALPHA_ROWS) - 1
        plate.text("f-ink" if winner else "f-muted", label, ALPHA_X, y, 12)
        width = ALPHA_W * value / ALPHA_MAX
        plate.add(f'<rect class="{"f-bid" if winner else "f-muted"}" fill-opacity="{1 if winner else .45}" '
                  f'x="{ALPHA_X}" y="{y + 9}" width="{number(width)}" height="10" rx="1.5"/>')
        plate.text("f-ink", f"{value:.6f}", ALPHA_X + width + 10, y + 18, 12)
    gain = ALPHA_ROWS[-1][1] / ALPHA_ROWS[0][1] - 1
    plate.text("f-bid", f"+{gain * 100:.1f}% over the single model", ALPHA_X, ALPHA_TOP + 3 * ALPHA_PITCH - 8, 12)


def embargo_panel(plate):
    plate.text("f-ink", "Closing a leak in validation", ERA_X, 32, 24, face="display")
    plate.text("f-muted", "weekly eras, 60-day target", ERA_X, 52, 11)
    train_end = TEST_START - EMBARGO_ERAS
    validation = ["bid"] * (ERA_COUNT - TEST_START)
    before = ["ink"] * (TEST_START - 1 - OVERLAP_ERAS) + ["ask"] * OVERLAP_ERAS + ["embargo"] + validation
    after = ["ink"] * train_end + ["embargo"] * EMBARGO_ERAS + validation
    era_row(plate, 98, before)
    era_row(plate, 156, after)
    plate.text("f-ask", "1-era embargo: 8 eras overlap", ERA_X, 88, 11)
    plate.text("f-ink", "9-era embargo: no overlap", ERA_X, 146, 11)
    legend_y = 196
    for x, kind, text in [(ERA_X, "ink", "train"), (ERA_X + 74, "ask", "leaking"), (ERA_X + 160, "bid", "validation")]:
        plate.add(f'<rect class="f-{kind}" x="{number(x)}" y="{legend_y - 8}" width="8" height="8"/>')
        plate.text("f-muted", text, x + 14, legend_y, 11)
    plate.add(f'<rect class="s-muted hair" stroke-dasharray="1.5 1.5" x="{number(ERA_X + 252)}" y="{legend_y - 8}" width="8" height="8"/>')
    plate.text("f-muted", "dropped", ERA_X + 266, legend_y, 11)


def build(theme, fonts):
    plate = Plate(theme, fonts, HEIGHT, ALT)
    alpha_panel(plate)
    embargo_panel(plate)
    return plate.render()


NARROW_HEIGHT = 424
NARROW_ERA_PITCH, NARROW_ERA_SIZE = 7.9, 6.4


def build_narrow(theme, fonts):
    plate = Plate(theme, fonts, NARROW_HEIGHT, ALT, NARROW_WIDTH)
    right, usable = NARROW_WIDTH - 8, NARROW_WIDTH - 16

    plate.text("f-ink", "Training for what is scored", 8, 24, 20, face="display")
    plate.text("f-muted", "real Alpha, 150 most recent eras", 8, 42, 11)
    for index, (label, value) in enumerate(ALPHA_ROWS):
        y = 72 + index * 44
        winner = index == len(ALPHA_ROWS) - 1
        plate.text("f-ink" if winner else "f-muted", label, 8, y, 11)
        plate.text("f-ink", f"{value:.6f}", right, y, 11, "end")
        plate.add(f'<rect class="{"f-bid" if winner else "f-muted"}" fill-opacity="{1 if winner else .45}" '
                  f'x="8" y="{y + 7}" width="{number(usable * value / ALPHA_MAX)}" height="9" rx="1.5"/>')
    gain = ALPHA_ROWS[-1][1] / ALPHA_ROWS[0][1] - 1
    plate.text("f-bid", f"+{gain * 100:.1f}% over the single model", 8, 72 + 3 * 44 - 8, 11)

    top = 246
    plate.text("f-ink", "Closing a leak in validation", 8, top, 20, face="display")
    plate.text("f-muted", "weekly eras, 60-day target", 8, top + 18, 11)
    train_end = TEST_START - EMBARGO_ERAS
    validation = ["bid"] * (ERA_COUNT - TEST_START)
    rows = [
        ("f-ask", "1-era embargo: 8 eras overlap", ["ink"] * (TEST_START - 1 - OVERLAP_ERAS) + ["ask"] * OVERLAP_ERAS + ["embargo"] + validation),
        ("f-ink", "9-era embargo: no overlap", ["ink"] * train_end + ["embargo"] * EMBARGO_ERAS + validation),
    ]
    for index, (tone, label, kinds) in enumerate(rows):
        y = top + 48 + index * 44
        plate.text(tone, label, 8, y, 11)
        for era, kind in enumerate(kinds):
            x, size = number(8 + era * NARROW_ERA_PITCH), number(NARROW_ERA_SIZE)
            if kind == "embargo":
                plate.add(f'<rect class="s-muted hair" stroke-dasharray="1.5 1.5" x="{x}" y="{y + 8}" width="{size}" height="{size}"/>')
            else:
                plate.add(f'<rect class="f-{kind}" x="{x}" y="{y + 8}" width="{size}" height="{size}"/>')
    legend = [(8, top + 142, "ink", "train"), (110, top + 142, "ask", "leaking"),
              (8, top + 162, "bid", "validation"), (110, top + 162, "embargo", "dropped")]
    for x, y, kind, text in legend:
        if kind == "embargo":
            plate.add(f'<rect class="s-muted hair" stroke-dasharray="1.5 1.5" x="{x}" y="{y - 8}" width="8" height="8"/>')
        else:
            plate.add(f'<rect class="f-{kind}" x="{x}" y="{y - 8}" width="8" height="8"/>')
        plate.text("f-muted", text, x + 14, y, 11)
    return plate.render()
