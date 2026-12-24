"""Small technical diagrams for the project plates.

Each function draws into the plate at (x, y) within width w and returns the y where it ends.
Every diagram adapts to its width: the wide plates give it about 400 px, the phone plates 288 px.
Motion is one slow element per diagram (a packet on a rail, a ring on a node) and nothing else.
"""
from .kit import PALETTE, number

MONO_SIZE = 10
SUB_SIZE = 9.5


def chain(plate, x, y, w, nodes, stagger=False, inset=34, flow=True):
    """Nodes along a horizontal rail, each with a caption and a sub-caption.

    With stagger, captions alternate above and below the rail so a narrow width still fits them.
    Returns (node x positions, rail y, bottom y).
    """
    count = len(nodes)
    xs = [x + inset + i * (w - 2 * inset) / (count - 1) for i in range(count)]
    rail_y = y + (40 if stagger else 10)
    plate.add(f'<path class="s-rule" style="stroke-width:1.2" d="M{number(xs[0])} {rail_y} H{number(xs[-1])}"/>')
    bottom = rail_y
    for index, (caption, sub) in enumerate(nodes):
        above = stagger and index % 2 == 0
        node_x = number(xs[index])
        plate.add(f'<circle cx="{node_x}" cy="{rail_y}" r="4.5" fill="{PALETTE["void"]}" class="s-soft" style="stroke-width:1.4"/>')
        if above:
            plate.text("f-ink", caption, xs[index], rail_y - 22, MONO_SIZE, "label", "middle")
            plate.text("f-soft", sub, xs[index], rail_y - 10, SUB_SIZE, "mono", "middle")
        else:
            plate.text("f-ink", caption, xs[index], rail_y + 24, MONO_SIZE, "label", "middle")
            plate.text("f-soft", sub, xs[index], rail_y + 37, SUB_SIZE, "mono", "middle")
            bottom = max(bottom, rail_y + 37)
    if flow:
        span = number(xs[-1] - xs[0])
        plate.style(
            f"@keyframes run{{0%{{transform:translateX(0);opacity:0}}12%{{opacity:1}}88%{{opacity:1}}100%{{transform:translateX({span}px);opacity:0}}}}"
            ".packet{animation:run 7.5s cubic-bezier(.45,0,.55,1) infinite}"
        )
        plate.add(f'<circle class="packet f-signal" cx="{number(xs[0])}" cy="{rail_y}" r="2.6"/>')
    return xs, rail_y, bottom


def auron(plate, x, y, w):
    nodes = [("Stablecoin", "USDC"), ("Settlement", "Solana"), ("Orchestration", "verify, route"), ("Local rails", "UPI")]
    xs, rail_y, bottom = chain(plate, x, y, w, nodes, stagger=plate.narrow)
    arc_top = bottom + 22
    left, right = xs[0], xs[-1]
    plate.add(
        f'<path class="s-crimson round" style="stroke-width:1.2;stroke-dasharray:3 4" '
        f'd="M{number(right)} {bottom + 10} C{number(right)} {arc_top + 34} {number(left)} {arc_top + 34} {number(left)} {bottom + 10}"/>'
        f'<path class="f-crimson" d="M{number(left - 3.5)} {bottom + 14} L{number(left)} {bottom + 8} L{number(left + 3.5)} {bottom + 14} Z"/>'
    )
    plate.text("f-soft", "refund on failed payout, on-chain", (left + right) / 2, arc_top + 30, SUB_SIZE, "mono", "middle")
    return arc_top + 44


def ashlar(plate, x, y, w):
    plate.text("f-soft", "RULE, PLAIN ENGLISH", x, y + 8, SUB_SIZE, "label", tracking=1)
    quote = '"pay every approved invoice every Friday"'
    size = min(MONO_SIZE + 1, (w / len(quote)) / 0.6)
    plate.text("f-ink", quote, x, y + 26, size, "mono")
    nodes = [("Compile", "fixed program"), ("Fetch", "gate 1"), ("Compliance", "gate 2"), ("Approval", "gate 3"), ("Guardrail", "gate 4"), ("Settle", "gate 5"), ("Verifier", "standalone")]
    xs, rail_y, bottom = chain(plate, x, y + 40, w, nodes, stagger=True, inset=26)
    plate.add(
        f'<circle class="ping s-crimson" cx="{number(xs[-1])}" cy="{rail_y}" r="9" style="stroke-width:1"/>'
    )
    base = bottom + 22
    plate.add(
        f'<circle class="s-crimson" cx="{number(x + 6)}" cy="{base - 3}" r="4.5" style="stroke-width:1.2;stroke-dasharray:2 2"/>'
    )
    plate.text("f-soft", "AI agent advises and cannot sign", x + 18, base, SUB_SIZE, "mono")
    return base + 12


def xypher(plate, x, y, w):
    nodes = [("Sources", "positions, bank"), ("Enclave", "risk engine"), ("Tier", "attested")]
    xs, rail_y, bottom = chain(plate, x, y, w, nodes, inset=44)
    top = bottom + 22
    plate.text("f-soft", "MAX LOAN TO VALUE BY TIER", x, top, SUB_SIZE, "label", tracking=1)
    label_w = 74
    bar_x = x + label_w
    bar_w = w - label_w - 40
    rows = (("Sovereign", 90), ("Assured", 80), ("Verified", 70), ("Building", 60))
    row_y = top + 14
    for name, value in rows:
        plate.text("f-soft", name, x, row_y + 8, SUB_SIZE, "mono")
        plate.add(f'<rect class="f-raised" x="{number(bar_x)}" y="{row_y}" width="{number(bar_w)}" height="9"/>')
        plate.add(f'<rect class="f-crimson" x="{number(bar_x)}" y="{row_y}" width="{number(bar_w * value / 100)}" height="9"/>')
        plate.text("f-ink", f"{value}%", bar_x + bar_w + 8, row_y + 8, SUB_SIZE, "mono")
        row_y += 17
    plate.text("f-soft", "Restricted", x, row_y + 8, SUB_SIZE, "mono")
    plate.text("f-signal", "ineligible", bar_x, row_y + 8, SUB_SIZE, "mono")
    aave_x = bar_x + bar_w * 0.66
    plate.add(f'<path class="s-soft hair" style="stroke-dasharray:2 3" d="M{number(aave_x)} {top + 8} V{row_y + 12}"/>')
    plate.text("f-soft", "Aave v3: 66%", aave_x + 4, top + 4, SUB_SIZE, "mono")
    return row_y + 24


def quant(plate, x, y, w):
    plate.text("f-soft", "REAL ALPHA, 150 MOST RECENT VALIDATION ERAS", x, y + 8, SUB_SIZE, "label", tracking=0.8)
    rows = (("Single model", 0.003187), ("Plain bagging", 0.003207), ("Liquidity-weighted ensemble", 0.004152))
    bar_x = x
    bar_w = w - 70
    row_y = y + 26
    top_value = max(value for _, value in rows)
    for index, (name, value) in enumerate(rows):
        plate.text("f-soft", name, bar_x, row_y + 2, SUB_SIZE, "mono")
        width = bar_w * value / top_value
        hero = index == len(rows) - 1
        plate.add(f'<rect class="{"f-crimson" if hero else "f-ember"}" x="{number(bar_x)}" y="{row_y + 7}" width="{number(width)}" height="10"/>')
        plate.text("f-ink", f"{value:.6f}", bar_x + width + 8, row_y + 16, SUB_SIZE, "mono")
        row_y += 36
    plate.text("f-ink", "+30.3%", bar_x + 8, row_y - 36 + 16, SUB_SIZE, "label")
    plate.text("f-soft", "vs single model, local scoring, zero stake", x, row_y - 2, SUB_SIZE, "mono")
    return row_y + 6


def netblock(plate, x, y, w):
    """An illustrative topology with one anomalous device. It is a schematic, not measured data."""
    height = 150
    core = (x + w * 0.5, y + height * 0.5)
    routers = [(x + w * 0.2, y + height * 0.32), (x + w * 0.8, y + height * 0.28), (x + w * 0.5, y + height * 0.9)]
    devices = [
        (x + w * 0.05, y + height * 0.12), (x + w * 0.07, y + height * 0.68), (x + w * 0.95, y + height * 0.08),
        (x + w * 0.93, y + height * 0.62), (x + w * 0.3, y + height * 0.96), (x + w * 0.7, y + height * 0.95),
    ]
    links = [(core, r) for r in routers] + [(routers[0], devices[0]), (routers[0], devices[1]), (routers[1], devices[2]), (routers[1], devices[3]), (routers[2], devices[4]), (routers[2], devices[5])]
    anomaly = devices[3]
    for (ax, ay), (bx, by) in links:
        plate.add(f'<path class="s-rule" style="stroke-width:1.2" d="M{number(ax)} {number(ay)} L{number(bx)} {number(by)}"/>')
    ax, ay = routers[1]
    plate.add(
        f'<path class="trace s-signal round" style="stroke-width:1.4;stroke-dasharray:3 5" d="M{number(anomaly[0])} {number(anomaly[1])} L{number(ax)} {number(ay)} L{number(core[0])} {number(core[1])}"/>'
    )
    plate.style("@keyframes trace{to{stroke-dashoffset:-16}}.trace{animation:trace 2.6s linear infinite}")
    for (cx, cy) in routers:
        plate.add(f'<rect x="{number(cx - 5)}" y="{number(cy - 5)}" width="10" height="10" fill="{PALETTE["void"]}" class="s-soft" style="stroke-width:1.4"/>')
    for (cx, cy) in devices:
        if (cx, cy) != anomaly:
            plate.add(f'<circle cx="{number(cx)}" cy="{number(cy)}" r="3.5" fill="{PALETTE["void"]}" class="s-soft" style="stroke-width:1.2"/>')
    plate.add(f'<circle cx="{number(core[0])}" cy="{number(core[1])}" r="6.5" fill="{PALETTE["void"]}" class="s-ink" style="stroke-width:1.6"/>')
    plate.add(f'<circle class="ping s-crimson" cx="{number(anomaly[0])}" cy="{number(anomaly[1])}" r="9" style="stroke-width:1.2"/>')
    plate.add(f'<circle class="f-crimson" cx="{number(anomaly[0])}" cy="{number(anomaly[1])}" r="4"/>')
    plate.text("f-signal", "anomalous behavior", anomaly[0] - 10, anomaly[1] + (22 if anomaly[1] < y + height * 0.8 else -12), SUB_SIZE, "mono", "end")
    plate.text("f-soft", "illustrative topology, not measured data", x, y + height + 22, SUB_SIZE, "mono")
    return y + height + 34
