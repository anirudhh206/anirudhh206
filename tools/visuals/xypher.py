"""Xypher plate: private data in, one credit tier out, and what each tier unlocks.

Tier names and maximum loan-to-value come from Xypher's README (a design table, not measured
results). The Aave v3 reference line is the README's own 66% comparison.
"""
from .kit import NARROW_WIDTH, Plate, number

HEIGHT = 262
SOURCES = ["Aave", "Morpho", "Compound", "Bank, via Plaid"]
TIERS = [("Sovereign", 90), ("Assured", 80), ("Verified", 70), ("Building", 60), ("Restricted", None)]
AAVE_LTV = 66
SOURCE_X, SOURCE_TOP, SOURCE_PITCH = 24, 70, 38
ENCLAVE_X, ENCLAVE_Y, ENCLAVE_W, ENCLAVE_H = 176, 64, 140, 128
BARS_X, BARS_W, ROW_TOP, ROW_PITCH = 592, 190, 70, 36
VALUE_X = 810
ALT = ("Xypher: financial data from Aave, Morpho, Compound and a bank enters a hardware enclave; "
       "only a credit tier leaves it. Maximum loan to value by tier: Sovereign 90%, Assured 80%, "
       "Verified 70%, Building 60%, Restricted ineligible, against 66% on Aave v3.")


def corner_brackets(x, y, w, h, arm=12):
    """Open corners instead of a closed box: a boundary that data can only cross at one point."""
    return (
        f"M{x} {y + arm} V{y} H{x + arm} M{x + w - arm} {y} H{x + w} V{y + arm} "
        f"M{x + w} {y + h - arm} V{y + h} H{x + w - arm} M{x + arm} {y + h} H{x} V{y + h - arm}"
    )


def build(theme, fonts):
    plate = Plate(theme, fonts, HEIGHT, ALT)
    plate.arrow_markers()
    plate.fade_gradient("g-bid", "bid", 0.55)
    plate.style(
        ".bar{fill:url(#g-bar)}"
        ".flow{stroke-dasharray:3 5;animation:march 1.4s linear infinite}"
        "@keyframes march{to{stroke-dashoffset:-8}}"
    )
    plate.define(
        f'<linearGradient id="g-bar" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{plate.palette["bid"]}" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="{plate.palette["bid"]}" stop-opacity=".9"/></linearGradient>'
    )

    enclave_mid_y = ENCLAVE_Y + ENCLAVE_H / 2
    for index, source in enumerate(SOURCES):
        y = SOURCE_TOP + index * SOURCE_PITCH
        plate.text("f-muted", source, SOURCE_X, y + 4, 12)
        start_x, end_x = SOURCE_X + 124, ENCLAVE_X - 2
        plate.add(
            f'<path class="flow s-muted hair" d="M{start_x} {y} C{start_x + 26} {y} {end_x - 26} '
            f'{number(enclave_mid_y)} {end_x} {number(enclave_mid_y)}"/>'
        )

    plate.add(f'<path class="s-ink thin round" d="{corner_brackets(ENCLAVE_X, ENCLAVE_Y, ENCLAVE_W, ENCLAVE_H)}"/>')
    centre_x = ENCLAVE_X + ENCLAVE_W / 2
    plate.text("f-ink", "Risk engine", centre_x, enclave_mid_y - 2, 22, "middle", "display")
    plate.text("f-muted", "inside a TEE", centre_x, enclave_mid_y + 20, 12, "middle")

    exit_x = ENCLAVE_X + ENCLAVE_W
    plate.add(
        f'<path class="s-bid thin" d="M{exit_x + 2} {number(enclave_mid_y)} H{BARS_X - 118}" marker-end="url(#head-bid)"/>'
    )
    plate.text("f-bid", "only the tier leaves", (exit_x + BARS_X - 118) / 2 + 2, enclave_mid_y - 12, 11, "middle")

    scale = BARS_W / 100
    for index, (name, ltv) in enumerate(TIERS):
        y = ROW_TOP + index * ROW_PITCH
        plate.text("f-ink", name, BARS_X - 14, y + 6, 20, "end", "display")
        if ltv is None:
            plate.text("f-ask", "ineligible", BARS_X, y + 5, 12)
            continue
        plate.add(f'<rect class="bar" x="{BARS_X}" y="{y - 9}" width="{number(ltv * scale)}" height="18" rx="1.5"/>')
        plate.add(f'<path class="s-bid thin" d="M{number(BARS_X + ltv * scale)} {y - 9} v18"/>')
        plate.text("f-ink", f"{ltv}%", VALUE_X, y + 5, 12, "end")

    aave_x = BARS_X + AAVE_LTV * scale
    bottom = ROW_TOP + (len(TIERS) - 1) * ROW_PITCH + 18
    plate.add(f'<path class="s-muted hair" stroke-dasharray="3 3" d="M{number(aave_x)} {ROW_TOP - 24} V{bottom}"/>')
    plate.text("f-muted", "Aave v3 66%", aave_x, ROW_TOP - 32, 11, "middle")
    plate.text("f-muted", "max loan to value", BARS_X, HEIGHT - 12, 11)
    return plate.render()


NARROW_HEIGHT = 366
NARROW_BARS_X, NARROW_BARS_W, NARROW_ROW_TOP, NARROW_ROW_PITCH = 100, 170, 198, 30


def build_narrow(theme, fonts):
    plate = Plate(theme, fonts, NARROW_HEIGHT, ALT, NARROW_WIDTH)
    plate.arrow_markers()
    plate.define(
        f'<linearGradient id="g-bar" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{plate.palette["bid"]}" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="{plate.palette["bid"]}" stop-opacity=".9"/></linearGradient>'
    )
    plate.style(".bar{fill:url(#g-bar)}.flow{stroke-dasharray:3 5;animation:march 1.4s linear infinite}@keyframes march{to{stroke-dashoffset:-8}}")
    centre = NARROW_WIDTH / 2

    plate.text("f-muted", "Aave, Morpho, Compound,", centre, 16, 11, "middle")
    plate.text("f-muted", "and a bank, via Plaid", centre, 32, 11, "middle")
    plate.add(f'<path class="flow s-muted hair" d="M{centre} 42 V62" marker-end="url(#head-muted)"/>')
    plate.add(f'<path class="s-ink thin round" d="{corner_brackets(8, 68, NARROW_WIDTH - 16, 54, 10)}"/>')
    plate.text("f-ink", "Risk engine", centre, 98, 21, "middle", "display")
    plate.text("f-muted", "inside a TEE", centre, 114, 11, "middle")
    plate.add(f'<path class="s-bid thin" d="M{centre} 128 V152" marker-end="url(#head-bid)"/>')
    plate.text("f-bid", "only the tier leaves", centre + 12, 144, 11)

    scale = NARROW_BARS_W / 100
    for index, (name, ltv) in enumerate(TIERS):
        y = NARROW_ROW_TOP + index * NARROW_ROW_PITCH
        plate.text("f-ink", name, NARROW_BARS_X - 10, y + 5, 17, "end", "display")
        if ltv is None:
            plate.text("f-ask", "ineligible", NARROW_BARS_X, y + 4, 11)
            continue
        plate.add(f'<rect class="bar" x="{NARROW_BARS_X}" y="{y - 8}" width="{number(ltv * scale)}" height="16" rx="1.5"/>')
        plate.add(f'<path class="s-bid thin" d="M{number(NARROW_BARS_X + ltv * scale)} {y - 8} v16"/>')
        plate.text("f-ink", f"{ltv}%", NARROW_WIDTH - 8, y + 4, 11, "end")
    aave_x = NARROW_BARS_X + AAVE_LTV * scale
    bottom = NARROW_ROW_TOP + (len(TIERS) - 1) * NARROW_ROW_PITCH + 12
    plate.add(f'<path class="s-muted hair" stroke-dasharray="3 3" d="M{number(aave_x)} {NARROW_ROW_TOP - 14} V{bottom}"/>')
    plate.text("f-muted", "Aave v3 66%", aave_x, bottom + 16, 10, "middle")
    plate.text("f-muted", "max loan to value", NARROW_BARS_X, NARROW_ROW_TOP - 22, 11)
    return plate.render()
