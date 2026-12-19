"""Generate every hand-designed SVG for the profile README.

Concept: the hero is a Solana block. Transactions (bars) fill every lane, glowing
by priority fee; the ones that spell the name ignite on load.

Run:  python3 tools/generate_assets.py
Pure standard library. Every SVG is self-contained (no external fonts or
images), because GitHub renders README SVGs in a sandbox that blocks requests.
"""
import pathlib
import random
import textwrap
from xml.sax.saxutils import escape as esc

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PROJECTS_DIR = ASSETS / "projects"
PROFILE = ROOT / "profile"
for directory in (ASSETS, PROJECTS_DIR, PROFILE):
    directory.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------------------
# CONFIG
# ----------------------------------------------------------------------------
DISPLAY_NAME = "ANIRUDH"
HANDLE = "anirudhh206"
ROLE = "Rust systems engineer"
HERO_LINE = "I write Rust inside Solana's validator. My fix to agave's transaction scheduler is merged."

FIX = dict(
    heading=["A bank can change while", "the slot stays the same."],
    body=("During a sad leader handover, a new bank replaces the old one in the same slot. "
          "agave's scheduler only rebuilt its cost pacer when the slot changed, so it kept "
          "pacing against the discarded bank. I keyed the transition on bank_id instead."),
    credit="Merged in anza-xyz/agave #15056",
    slot="slot 412",
    old_bank="bank 7",
    new_bank="bank 8",
    diff_removed="if *scheduling_slot == decision_slot {",
    diff_added="if *scheduling_bank_id == decision_bank_id {",
)

PROJECTS = [
    dict(file="ashlar", glyph="chain", name="Ashlar",
         body="Turns a plain-English payment rule into a fixed on-chain program with spend caps, "
              "and a signed proof trail anyone can check against the ledger.",
         tech="Rust, Anchor, TypeScript, Solana"),
    dict(file="quant", glyph="embargo", name="Numerai Signals model",
         body="A live market model on Numerai. I found a label leak in my own validation and "
              "closed it by widening the embargo from 1 to 9 eras.",
         tech="Python, LightGBM, SEC EDGAR data"),
    dict(file="pinocchio", glyph="compute", name="Solana Native Dev",
         body="Solana programs written without a framework, using Pinocchio, "
              "to keep compute costs as low as possible.",
         tech="Rust, Pinocchio"),
    dict(file="xypher", glyph="enclave", name="Xypher",
         body="Private credit scores for DeFi lending, computed inside secure hardware "
              "and published on-chain as attestations.",
         tech="TypeScript, Solidity, Chainlink, TEE"),
]

# Palette: a furnace. Transactions glow by priority fee; cold grey marks what was thrown away.
VOID = "#000000"
EDGE = "#2B130C"
FEE_LOW, FEE_MID, FEE_HIGH = "#2A0C06", "#5C1608", "#9A2A0C"
FLAME = "#FF5A1F"
AMBER = "#FFB627"
WHITE_HOT = "#FFF3DF"
BODY = "#D2C6BD"
ASH = "#8C7F78"
COLD = "#4F4541"
CODE_BG = "#140A07"

SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
CODE = "'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

REDUCED_MOTION = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"

# 5x7 glyphs for the display name; '#' marks a filled cell.
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
}


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def write(path, text):
    pathlib.Path(path).write_text(text, encoding="utf-8")
    print("wrote", pathlib.Path(path).relative_to(ROOT), f"({len(text) / 1024:.1f} KB)")


def svg(width, height, title, body, style=""):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-label="{esc(title)}">\n'
            f'<title>{esc(title)}</title>\n<style>{style}{REDUCED_MOTION}</style>\n{body}\n</svg>\n')


def text_lines(lines, x, y, size, color, leading, weight=400, family=SANS):
    return "".join(
        f'<text x="{x}" y="{y + i * leading}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{color}">{esc(line)}</text>'
        for i, line in enumerate(lines))


def name_mask(word):
    """Row-major boolean grid of the display name, one blank column between letters."""
    rows = [""] * 7
    for index, letter in enumerate(word):
        spacer = "." if index < len(word) - 1 else ""
        for r in range(7):
            rows[r] += GLYPHS[letter][r] + spacer
    return [[cell == "#" for cell in row] for row in rows]


def split_run(length, rng, max_piece):
    pieces = []
    while length > 0:
        piece = min(length, rng.randint(1, max_piece))
        pieces.append(piece)
        length -= piece
    return pieces


# ----------------------------------------------------------------------------
# hero: a packed block whose highlighted transactions spell the name
# ----------------------------------------------------------------------------
def hero():
    rng = random.Random(15056)
    mask = name_mask(DISPLAY_NAME)
    cols = len(mask[0])
    width, height = 1280, 620
    left, top = 64, 96
    cell_w = (width - 2 * left) / cols
    lane_h, lane_gap, lanes_per_row = 14, 3, 2
    pad_rows = 2  # background-only rows above and below the name
    total_rows = 7 + 2 * pad_rows

    background, name_bars = [], []
    for row in range(total_rows):
        name_row = row - pad_rows
        in_name = 0 <= name_row < 7
        row_cells = mask[name_row] if in_name else [False] * cols
        row_fade = 1.0 if in_name else 0.75
        for lane in range(lanes_per_row):
            y = top + (row * lanes_per_row + lane) * (lane_h + lane_gap)
            col = 0
            while col < cols:
                is_name = row_cells[col]
                end = col
                while end < cols and row_cells[end] == is_name:
                    end += 1
                for piece in split_run(end - col, rng, 3 if is_name else 5):
                    x = left + col * cell_w + 2
                    w = piece * cell_w - 4
                    if is_name:
                        heat = rng.random()
                        color = AMBER if heat < 0.22 else WHITE_HOT
                        delay = 0.35 + (x - left) / (width - 2 * left) * 1.1 + rng.random() * 0.12
                        name_bars.append(
                            f'<rect class="tx" x="{x:.1f}" y="{y}" width="{w:.1f}" height="{lane_h}" rx="2" '
                            f'style="--c:{color};animation-delay:{delay:.2f}s"/>')
                    elif rng.random() > 0.18:
                        fee = rng.random()
                        # inside the name rows only low fees, so the letters read clearly
                        if in_name:
                            fill = FEE_MID if fee < 0.25 else FEE_LOW
                        else:
                            fill = FLAME if fee < 0.03 else FEE_HIGH if fee < 0.15 else FEE_MID if fee < 0.45 else FEE_LOW
                        background.append(
                            f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{lane_h}" rx="2" '
                            f'fill="{fill}" fill-opacity="{row_fade:.2f}"/>')
                    col += piece

    block_bottom = top + total_rows * lanes_per_row * (lane_h + lane_gap)
    style = (f".tx{{fill:{FEE_MID};animation:ignite .5s ease-out both}}"
             f"@keyframes ignite{{0%{{fill:{FEE_MID}}}45%{{fill:#FFFFFF}}100%{{fill:var(--c)}}}}"
             f"@media (prefers-reduced-motion: reduce){{.tx{{fill:var(--c)}}}}")
    block_mid = (top + block_bottom) / 2
    defs = (
        f'<defs><radialGradient id="heat" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="{FLAME}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{FLAME}" stop-opacity="0"/></radialGradient>'
        f'<filter id="glow" x="-5%" y="-20%" width="110%" height="140%">'
        f'<feGaussianBlur in="SourceGraphic" stdDeviation="7" result="b"/>'
        f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    body = (
        defs
        + f'<rect width="{width}" height="{height}" rx="20" fill="{VOID}" stroke="{EDGE}" stroke-width="1.5"/>'
        + f'<ellipse cx="{width / 2}" cy="{block_mid}" rx="{width * 0.55}" ry="{(block_bottom - top) * 0.9}" fill="url(#heat)"/>'
        + f'<text x="{left}" y="56" font-family="{SANS}" font-size="20" font-weight="600" fill="{WHITE_HOT}">{esc(HANDLE)}</text>'
        + f'<text x="{width - left}" y="56" text-anchor="end" font-family="{SANS}" font-size="20" fill="{ASH}">{esc(ROLE)}</text>'
        + "".join(background)
        + '<g filter="url(#glow)">' + "".join(name_bars) + "</g>"
        + text_lines(textwrap.wrap(HERO_LINE, 62), left, block_bottom + 64, 30, WHITE_HOT, 40, weight=600)
    )
    return svg(width, height, f"{DISPLAY_NAME}: {HERO_LINE}", body, style)


# ----------------------------------------------------------------------------
# the fix: the bug, drawn, with the real diff line
# ----------------------------------------------------------------------------
def fix_card():
    width, height = 1280, 470
    left = 56
    heading = text_lines(FIX["heading"], left, 104, 40, WHITE_HOT, 50, weight=800)
    body = text_lines(textwrap.wrap(FIX["body"], 58), left, 196, 18, BODY, 29)
    credit = (f'<text x="{left}" y="{height - 52}" font-family="{SANS}" font-size="19" '
              f'font-weight="700" fill="{AMBER}">{esc(FIX["credit"])}</text>')

    # diagram: one slot, the old bank replaced by the new bank
    dx, dy, dw = 690, 64, 534
    bank_w = (dw - 36) / 2
    old_x, new_x = dx + 12, dx + 24 + bank_w
    old_mid, new_mid = old_x + bank_w / 2, new_x + bank_w / 2
    diagram = (
        f'<rect x="{dx}" y="{dy}" width="{dw}" height="96" rx="10" fill="none" stroke="{ASH}" stroke-width="1.5"/>'
        f'<text x="{dx + 14}" y="{dy - 12}" font-family="{SANS}" font-size="15" fill="{ASH}">{esc(FIX["slot"])}</text>'
        f'<rect x="{old_x}" y="{dy + 14}" width="{bank_w:.1f}" height="68" rx="6" fill="{VOID}" '
        f'stroke="{COLD}" stroke-width="2" stroke-dasharray="6 5"/>'
        f'<text x="{old_mid:.1f}" y="{dy + 55}" text-anchor="middle" font-family="{SANS}" font-size="17" '
        f'fill="{ASH}" text-decoration="line-through">{esc(FIX["old_bank"])}, discarded</text>'
        f'<rect x="{new_x:.1f}" y="{dy + 14}" width="{bank_w:.1f}" height="68" rx="6" fill="{FLAME}"/>'
        f'<text x="{new_mid:.1f}" y="{dy + 55}" text-anchor="middle" font-family="{SANS}" font-size="17" '
        f'font-weight="700" fill="{VOID}">{esc(FIX["new_bank"])}, live</text>'
    )
    pointers = ""
    for label, target, color, ok in [
            ("before: keyed on slot", old_mid, ASH, False),
            ("after: keyed on bank_id", new_mid, AMBER, True)]:
        dash = "" if ok else ' stroke-dasharray="4 4"'
        pointers += (
            f'<path d="M{target:.1f} {dy + 96} V{dy + 128}" fill="none" stroke="{color}" stroke-width="2"{dash}/>'
            f'<text x="{target:.1f}" y="{dy + 152}" text-anchor="middle" font-family="{SANS}" font-size="16" '
            f'fill="{color}" font-weight="{700 if ok else 400}">{esc(label)}</text>')

    code_y = dy + 196
    code = (
        f'<rect x="{dx}" y="{code_y}" width="{dw}" height="96" rx="10" fill="{CODE_BG}"/>'
        f'<text x="{dx + 20}" y="{code_y + 38}" font-family="{CODE}" font-size="15" fill="{ASH}">'
        f'- {esc(FIX["diff_removed"])}</text>'
        f'<text x="{dx + 20}" y="{code_y + 70}" font-family="{CODE}" font-size="15" fill="{AMBER}">'
        f'+ {esc(FIX["diff_added"])}</text>'
    )
    content = (f'<rect width="{width}" height="{height}" rx="20" fill="{VOID}" stroke="{EDGE}" stroke-width="1.5"/>'
               + heading + body + credit + diagram + pointers + code)
    return svg(width, height, " ".join(FIX["heading"]) + " " + FIX["body"], content)


# ----------------------------------------------------------------------------
# project rows: each gets a small drawing of its own idea
# ----------------------------------------------------------------------------
def glyph(kind, x, y):
    """A 200x110 line drawing anchored at (x, y)."""
    stroke = f'fill="none" stroke="{BODY}" stroke-width="2.5"'
    if kind == "chain":
        parts = []
        for i in range(4):
            bx = x + i * 52
            fill = AMBER if i == 3 else "none"
            parts.append(f'<rect x="{bx}" y="{y + 34}" width="36" height="36" rx="5" fill="{fill}" '
                         f'stroke="{BODY}" stroke-width="2.5"/>')
            if i:
                parts.append(f'<path d="M{bx - 16} {y + 52} H{bx}" {stroke}/>')
        parts.append(f'<path d="M{x + 165} {y + 53} l6 6 l12 -13" {stroke}/>')
        return "".join(parts)
    if kind == "embargo":
        parts = [f'<path d="M{x} {y + 70} H{x + 200}" {stroke}/>']
        for i in range(21):
            in_gap = 9 <= i <= 17
            parts.append(f'<path d="M{x + i * 10} {y + 60} V{y + 80}" fill="none" '
                         f'stroke="{BODY}" stroke-width="2" stroke-opacity="{0.3 if in_gap else 1}"/>')
        parts.append(f'<rect x="{x + 88}" y="{y + 30}" width="84" height="20" rx="4" fill="{AMBER}"/>')
        parts.append(f'<text x="{x + 130}" y="{y + 45}" text-anchor="middle" font-family="{SANS}" '
                     f'font-size="13" font-weight="700" fill="{VOID}">9 eras</text>')
        return "".join(parts)
    if kind == "compute":
        return (f'<rect x="{x}" y="{y + 28}" width="200" height="22" rx="4" fill="none" stroke="{BODY}" '
                f'stroke-width="2.5" stroke-dasharray="5 4"/>'
                f'<rect x="{x}" y="{y + 64}" width="62" height="22" rx="4" fill="{AMBER}" stroke="{BODY}" stroke-width="2.5"/>')
    if kind == "enclave":
        return (f'<rect x="{x + 40}" y="{y + 8}" width="120" height="96" rx="8" {stroke}/>'
                f'<rect x="{x + 70}" y="{y + 34}" width="60" height="44" rx="6" fill="{AMBER}" stroke="{BODY}" stroke-width="2.5"/>'
                f'<path d="M{x} {y + 56} H{x + 40} M{x + 160} {y + 56} H{x + 200}" {stroke}/>')
    raise ValueError(f"unknown glyph {kind}")


def project_row(project):
    width, height = 1280, 200
    text_x = 56
    body_lines = textwrap.wrap(project["body"], 74)[:2]
    content = (
        f'<rect width="{width}" height="{height}" rx="20" fill="{VOID}" stroke="{EDGE}" stroke-width="1.5"/>'
        + f'<g transform="translate(940 22) scale(1.4)">' + glyph(project["glyph"], 0, 0) + '</g>'
        + f'<text x="{text_x}" y="72" font-family="{SANS}" font-size="36" font-weight="800" '
          f'fill="{WHITE_HOT}">{esc(project["name"])}</text>'
        + text_lines(body_lines, text_x, 112, 18, BODY, 27)
        + f'<text x="{text_x}" y="{112 + len(body_lines) * 27 + 14}" font-family="{SANS}" font-size="16" '
          f'font-weight="600" fill="{FLAME}">{esc(project["tech"])}</text>'
    )
    return svg(width, height, f'{project["name"]}: {project["body"]}', content)


# ----------------------------------------------------------------------------
# fee buttons for the playable block (colours match tools/block/src/render.rs)
# ----------------------------------------------------------------------------
FEE_BUTTONS = [
    ("low", "Low fee", FEE_HIGH, WHITE_HOT),
    ("medium", "Medium fee", FLAME, VOID),
    ("high", "High fee", AMBER, VOID),
    ("max", "Max fee", WHITE_HOT, VOID),
]


def fee_button(label, fill, ink):
    width, height = 300, 72
    body = (f'<rect x=".75" y=".75" width="{width - 1.5}" height="{height - 1.5}" rx="14" fill="{VOID}" stroke="{EDGE}" stroke-width="1.5"/>'
            f'<rect x="14" y="14" width="{width - 28}" height="{height - 28}" rx="8" fill="{fill}"/>'
            f'<text x="{width / 2}" y="{height / 2 + 7}" text-anchor="middle" font-family="{SANS}" '
            f'font-size="20" font-weight="700" fill="{ink}">{esc(label)}</text>')
    return svg(width, height, f"Send a transaction with a {label.lower()}", body)


# ----------------------------------------------------------------------------
# placeholders for the stats cards (overwritten by the workflow on first run)
# ----------------------------------------------------------------------------
def placeholder(width, height, title):
    body = (f'<rect width="{width}" height="{height}" rx="16" fill="{VOID}" stroke="{EDGE}" stroke-width="1.5"/>'
            f'<text x="{width / 2}" y="{height / 2 - 6}" text-anchor="middle" font-family="{SANS}" '
            f'font-size="17" font-weight="700" fill="{AMBER}">{esc(title)}</text>'
            f'<text x="{width / 2}" y="{height / 2 + 20}" text-anchor="middle" font-family="{SANS}" '
            f'font-size="13" fill="{ASH}">Run the "Update profile cards" workflow once.</text>')
    return svg(width, height, f"{title} placeholder", body)


def main():
    write(ASSETS / "hero.svg", hero())
    write(ASSETS / "fix.svg", fix_card())
    for project in PROJECTS:
        write(PROJECTS_DIR / f'{project["file"]}.svg', project_row(project))
    for tier, label, fill, ink in FEE_BUTTONS:
        write(ASSETS / f"fee-{tier}.svg", fee_button(label, fill, ink))
    for path, title in [(PROFILE / "stats.svg", "GitHub stats"), (PROFILE / "top-langs.svg", "Top languages")]:
        if path.exists() and "placeholder" not in path.read_text(encoding="utf-8", errors="ignore")[:600]:
            print("kept real", path.relative_to(ROOT))
            continue
        write(path, placeholder(495, 195, title))


if __name__ == "__main__":
    main()
