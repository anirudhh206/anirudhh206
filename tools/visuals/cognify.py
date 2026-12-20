"""Cognify plate: one explainable decision, traced rule by rule.

The example is the worked query in Cognify's README: a 50 hour delay against a 48 hour limit,
a weather exception, and a decision to hold for manual review at 75% confidence.
"""
from .kit import NARROW_WIDTH, Plate, number

HEIGHT = 252
QUERY = "``Is a 50 hour delay acceptable?\""
FIRST_X, PITCH, CHAIN_Y = 90, 216, 106
STEPS = [
    ("Rule", ["DEL_001", "max delay is 48 hours"], "f-ink"),
    ("Violation", ["50 hours exceeds the limit", "payment withheld"], "f-ask"),
    ("Exception", ["EXCEP_001", "weather applies"], "f-bid"),
    ("Decision", ["hold for manual review", "confidence 75%"], "f-ink"),
]
GAUGE_MAX_HOURS, GAUGE_W = 60, 180
ALT = ("Cognify reasoning trace for 'Is a 50 hour delay acceptable?': rule DEL_001 sets a 48 hour maximum, "
       "50 hours is a violation, rule EXCEP_001 excuses it for weather, and the decision is to hold for "
       "manual review at 75% confidence.")


def gauge(plate, x, y):
    """A 0 to 60 hour scale with the 48 hour limit marked and the observed 50 hours in rust."""
    def at(hours):
        return x + GAUGE_W * hours / GAUGE_MAX_HOURS

    plate.add(f'<path class="s-grid thin" d="M{number(x)} {y} H{number(at(GAUGE_MAX_HOURS))}"/>')
    plate.add(f'<path class="s-ink thin" d="M{number(at(48))} {y - 7} V{y + 7}"/>')
    plate.add(f'<circle class="f-ask" cx="{number(at(50))}" cy="{y}" r="3.6"/>')
    plate.text("f-muted", "0", x, y + 22, 11, "middle")
    plate.text("f-muted", "60 h", at(GAUGE_MAX_HOURS), y + 22, 11, "middle")
    plate.text("f-ink", "48 h limit", at(48) - 6, y - 14, 11, "end")
    plate.text("f-ask", "50 h", at(50) + 8, y - 14, 11)


def build(theme, fonts):
    plate = Plate(theme, fonts, HEIGHT, ALT)
    plate.arrow_markers()
    plate.text("f-ink", QUERY, 24, 36, 26, face="display")
    xs = [FIRST_X + i * PITCH for i in range(len(STEPS))]

    for index, (x, (title, lines, tone)) in enumerate(zip(xs, STEPS)):
        plate.add(f'<circle class="{tone}" cx="{x}" cy="{CHAIN_Y}" r="6"/>')
        plate.text("f-ink", title, x, CHAIN_Y + 38, 24, "middle", "display")
        for offset, line in enumerate(lines):
            plate.text("f-muted", line, x, CHAIN_Y + 60 + offset * 18, 12, "middle")
        if index < len(xs) - 1:
            plate.add(f'<path class="s-muted thin" d="M{x + 16} {CHAIN_Y} H{xs[index + 1] - 20}" marker-end="url(#head-muted)"/>')
    gauge(plate, xs[1] - GAUGE_W / 2, CHAIN_Y + 112)
    return plate.render()


NARROW_HEIGHT = 376
NARROW_X = 20
NARROW_ROWS = (70, 136, 254, 320)  # the Violation row is taller: it carries the hours gauge


def build_narrow(theme, fonts):
    plate = Plate(theme, fonts, NARROW_HEIGHT, ALT, NARROW_WIDTH)
    plate.arrow_markers()
    plate.text("f-ink", QUERY, 8, 28, plate.fit_size(QUERY, NARROW_WIDTH - 16, 19, "display"), face="display")
    for index, (y, (title, lines, tone)) in enumerate(zip(NARROW_ROWS, STEPS)):
        plate.add(f'<circle class="{tone}" cx="{NARROW_X}" cy="{y}" r="6"/>')
        plate.text("f-ink", title, NARROW_X + 24, y + 6, 21, face="display")
        for offset, line in enumerate(lines):
            plate.text("f-muted", line, NARROW_X + 24, y + 24 + offset * 15, 11)
        if index < len(STEPS) - 1:
            plate.add(f'<path class="s-muted thin" d="M{NARROW_X} {y + 14} V{NARROW_ROWS[index + 1] - 18}" marker-end="url(#head-muted)"/>')
    gauge(plate, NARROW_X + 24, NARROW_ROWS[1] + 74)
    return plate.render()
