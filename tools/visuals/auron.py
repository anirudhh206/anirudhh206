"""Auron plate: the payment pipeline, with the refund path when a payout fails.

Facts come from Auron's own README: quote locked for 60 s, signed in Phantom, verified on Solana,
paid out through a UPI partner, SHA-256 receipt, USDC refunded on-chain if the payout fails, and
a 5 s average from verification to payout on the devnet run.
"""
from .kit import NARROW_WIDTH, Plate

HEIGHT = 200
FLOW_Y = 34
STEPS = [
    ("Quote", "60 s rate lock"),
    ("Sign", "in Phantom"),
    ("Verify", "on Solana"),
    ("Pay out", "UPI partner"),
    ("Receipt", "SHA-256"),
]
FIRST_X, STEP_X = 83, 166
ALT = ("Auron payment pipeline: Quote, Sign, Verify, Pay out, Receipt. "
       "If the payout fails, the USDC returns to the wallet on-chain.")


def build(theme, fonts):
    plate = Plate(theme, fonts, HEIGHT, ALT)
    plate.arrow_markers()
    plate.fade_gradient("g-bid", "bid", 0.5)
    xs = [FIRST_X + i * STEP_X for i in range(len(STEPS))]
    last_travel = xs[-1] - xs[0]
    plate.style(
        ".flow{stroke-dasharray:3 5;animation:march 1.4s linear infinite}"
        f".halo{{fill:none;stroke:{plate.palette['bid']};stroke-opacity:.35;stroke-width:1.4}}"
        ".refund{stroke-dasharray:4 4}"
        ".packet{animation:travel 7s ease-in-out infinite}"
        "@keyframes march{to{stroke-dashoffset:-8}}"
        f"@keyframes travel{{0%{{transform:translateX(0);opacity:0}}8%{{opacity:1}}"
        f"92%{{opacity:1}}100%{{transform:translateX({last_travel}px);opacity:0}}}}"
    )

    for left, right in zip(xs, xs[1:]):
        plate.add(f'<path class="flow s-muted thin" d="M{left + 16} {FLOW_Y} H{right - 20}" marker-end="url(#head-muted)"/>')
    plate.text("f-muted", "5 s average", (xs[2] + xs[3]) / 2, FLOW_Y - 14, 11, "middle")

    for x, (title, note) in zip(xs, STEPS):
        trusted = title == "Verify"
        plate.add(f'<circle class="{"f-bid" if trusted else "f-ink"}" cx="{x}" cy="{FLOW_Y}" r="6"/>')
        if trusted:
            plate.add(f'<circle class="halo" cx="{x}" cy="{FLOW_Y}" r="12"/>')
        plate.text("f-ink", title, x, FLOW_Y + 56, 27, "middle", "display")
        plate.text("f-muted", note, x, FLOW_Y + 78, 12, "middle")
    plate.add(f'<circle class="packet f-bid" cx="{xs[0]}" cy="{FLOW_Y}" r="3"/>')

    arc_start, arc_end, arc_y = xs[3], xs[0], FLOW_Y + 100
    plate.add(
        f'<path class="refund s-ask thin" d="M{arc_start} {arc_y} C{arc_start} {arc_y + 64} '
        f'{arc_end} {arc_y + 64} {arc_end} {arc_y + 4}" marker-end="url(#head-ask)"/>'
    )
    plate.text("f-ask", "if the payout fails, the USDC returns on-chain", (arc_start + arc_end) / 2, arc_y + 24, 12, "middle")
    return plate.render()


NARROW_HEIGHT = 330
NARROW_X, NARROW_TOP, NARROW_PITCH = 20, 34, 54


def build_narrow(theme, fonts):
    plate = Plate(theme, fonts, NARROW_HEIGHT, ALT, NARROW_WIDTH)
    plate.arrow_markers()
    ys = [NARROW_TOP + i * NARROW_PITCH for i in range(len(STEPS))]
    plate.style(
        ".flow{stroke-dasharray:3 5;animation:march 1.4s linear infinite}"
        f".halo{{fill:none;stroke:{plate.palette['bid']};stroke-opacity:.35;stroke-width:1.4}}"
        ".refund{stroke-dasharray:4 4}"
        ".packet{animation:travel 7s ease-in-out infinite}"
        "@keyframes march{to{stroke-dashoffset:-8}}"
        f"@keyframes travel{{0%{{transform:translateY(0);opacity:0}}8%{{opacity:1}}"
        f"92%{{opacity:1}}100%{{transform:translateY({ys[-1] - ys[0]}px);opacity:0}}}}"
    )
    for top, bottom in zip(ys, ys[1:]):
        plate.add(f'<path class="flow s-muted thin" d="M{NARROW_X} {top + 14} V{bottom - 18}" marker-end="url(#head-muted)"/>')

    for y, (title, note) in zip(ys, STEPS):
        trusted = title == "Verify"
        plate.add(f'<circle class="{"f-bid" if trusted else "f-ink"}" cx="{NARROW_X}" cy="{y}" r="6"/>')
        if trusted:
            plate.add(f'<circle class="halo" cx="{NARROW_X}" cy="{y}" r="12"/>')
        plate.text("f-ink", title, NARROW_X + 26, y + 2, 23, face="display")
        plate.text("f-muted", note, NARROW_X + 26, y + 20, 11)
        if title == "Pay out":
            plate.text("f-muted", "5 s average after verify", NARROW_X + 26, y + 34, 11)
    plate.add(f'<circle class="packet f-bid" cx="{NARROW_X}" cy="{ys[0]}" r="3"/>')

    right = NARROW_WIDTH - 22
    plate.add(
        f'<path class="refund s-ask thin" d="M140 {ys[3] - 2} H{right - 10} Q{right} {ys[3] - 2} {right} {ys[3] - 12} '
        f'V{ys[0] + 10} Q{right} {ys[0]} {right - 10} {ys[0]} H152" marker-end="url(#head-ask)"/>'
    )
    for offset, line in enumerate(("if the payout fails,", "the USDC returns", "on-chain")):
        plate.text("f-ask", line, 222, 104 + offset * 16, 11, "middle")
    return plate.render()
