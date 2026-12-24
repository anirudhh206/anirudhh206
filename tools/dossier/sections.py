"""The section plates between the banner and the activity graph: research domains, additional
repositories, the experiment log, the engineering environment, the open source header and the footer.

Every statement is drawn from a repository, a project README or the owner's brief; nothing is a
claim about work that has not been done.
"""
from .kit import PALETTE, Plate, number

# --- research domains -------------------------------------------------------------------------

DOMAINS = (
    ("A", "Quantitative engineering", "Statistical modelling and validation of market signals and forecasting systems.",
     ("Leakage-safe validation", "Ensemble methods", "Time-series forecasting"), "quant"),
    ("B", "Security engineering", "Detection, attestation and verification in networked and on-chain systems.",
     ("Network anomaly detection", "On-chain attestation", "Hardware-isolated compute"), "security"),
    ("C", "Artificial intelligence", "Multi-agent systems with explicit limits on what an agent may do.",
     ("Multi-agent coordination", "Symbolic reasoning", "Constrained AI agents"), "ai"),
    ("D", "Systems engineering", "Programs written close to the runtime, where compute cost is a design constraint.",
     ("Native Solana programs", "Docker and Kubernetes", "C++ and algorithms"), "systems"),
)

DOMAINS_ALT = (
    "Research domains. A, quantitative engineering: statistical modelling and validation of market signals and forecasting systems. "
    "B, security engineering: detection, attestation and verification in networked and on-chain systems. "
    "C, artificial intelligence: multi-agent systems with explicit limits on what an agent may do. "
    "D, systems engineering: programs written close to the runtime, where compute cost is a design constraint."
)

ICONS = {
    "quant": (
        '<path class="s-soft round" d="M6 6V42H44"/><path class="s-soft round" d="M10 34L19 25L26 30L35 15L42 20"/>'
        '<circle class="f-crimson" cx="35" cy="15" r="3"/>'
    ),
    "security": (
        '<path class="s-soft round" d="M24 4L42 14V34L24 44L6 34V14Z"/><circle class="s-soft" cx="24" cy="21" r="5"/>'
        '<path class="s-soft round" d="M24 26V34"/><circle class="f-crimson" cx="24" cy="21" r="1.8"/>'
    ),
    "ai": (
        f'<path class="s-soft round" d="M24 8L8 37H40Z"/><path class="s-faint round" d="M24 27L24 8M24 27L8 37M24 27L40 37"/>'
        f'<circle fill="{PALETTE["void"]}" class="s-soft" cx="24" cy="8" r="3.5"/><circle fill="{PALETTE["void"]}" class="s-soft" cx="8" cy="37" r="3.5"/>'
        f'<circle fill="{PALETTE["void"]}" class="s-soft" cx="40" cy="37" r="3.5"/><circle class="f-crimson" cx="24" cy="27" r="3.2"/>'
    ),
    "systems": (
        '<rect class="s-soft" x="12" y="12" width="24" height="24"/>'
        '<path class="s-soft round" d="M18 5V12M24 5V12M30 5V12M18 36V43M24 36V43M30 36V43M5 18H12M5 24H12M5 30H12M36 18H43M36 24H43M36 30H43"/>'
        '<rect class="f-crimson" x="20" y="20" width="8" height="8"/>'
    ),
}


def icon(plate, kind, x, y, size):
    plate.add(f'<g transform="translate({number(x)} {number(y)}) scale({size / 48:.3f})" style="stroke-width:1.5">{ICONS[kind]}</g>')


def topic_lines(plate, topics, x, baseline, width, size, leading):
    for topic in topics:
        plate.add(f'<rect class="f-crimson" x="{x}" y="{baseline - 4}" width="4" height="1.6"/>')
        baseline = plate.paragraph("f-ink", topic, x + 12, baseline, width - 12, size, "mono", leading)
    return baseline


def build_domains(fonts, width):
    plate = Plate(fonts, width, DOMAINS_ALT)
    m = plate.margin
    plate.header("RESEARCH DOMAINS", "4 AREAS")
    if not plate.narrow:
        gap = 20
        column = (plate.content_width - 3 * gap) / 4
        for index, (letter, title, text, topics, kind) in enumerate(DOMAINS):
            x = m + index * (column + gap)
            icon(plate, kind, x, 72, 44)
            plate.text("f-soft", letter, x + column, 84, 11, "label", "end")
            plate.paragraph("f-ink", title, x, 150, column, 16, "head", 20)
            plate.paragraph("f-soft", text, x, 196, column, 12.5, "body", 19)
            topic_lines(plate, topics, x, 288, column, 10.5, 17)
        return plate.render(346)
    y = 74
    for letter, title, text, topics, kind in DOMAINS:
        icon(plate, kind, m, y + 2, 34)
        plate.text("f-soft", letter, m + 17, y + 56, 10, "label", "middle")
        x, text_width = m + 50, plate.content_width - 50
        baseline = plate.paragraph("f-ink", title, x, y + 14, text_width, 15, "head", 19)
        baseline = plate.paragraph("f-soft", text, x, baseline + 2, text_width, 12.5, "body", 18.5)
        baseline = topic_lines(plate, topics, x, baseline + 4, text_width, 10, 16)
        y = baseline + 10
        plate.add(f'<path class="s-rule hair" d="M{m} {number(y - 6)} H{plate.width - m}"/>')
    return plate.render(int(y))


# --- additional repositories ------------------------------------------------------------------

ARCHIVE = (
    ("Cortex", "Lending on Hedera where collateral requirements follow a wallet's score instead of treating every address the same.", "Solidity / TypeScript"),
    ("Cognify", "Supply-chain finance run by multiple agents, with MeTTa symbolic reasoning and escrow contracts. Built for the ASI Alliance Hackathon.", "Python / MeTTa"),
    ("Traction Control", "Multi-agent growth engine for outreach and lead generation across Discord, Telegram, Twitter, Reddit, email and Hacker News.", "Python"),
    ("ClimateOS", "Flood early-warning model trained on India flood data from 2015 to 2024, predicting 24 to 48 hours ahead.", "Python / gradient boosting"),
    ("Solana Native Dev", "Solana programs written without a framework, using Pinocchio, to keep compute costs low.", "Rust / Pinocchio"),
)
ARCHIVE_ALT = "Additional repositories. " + " ".join(f"{name}: {text} Stack: {stack}." for name, text, stack in ARCHIVE)


def build_archive(fonts, width):
    plate = Plate(fonts, width, ARCHIVE_ALT)
    m = plate.margin
    plate.header("ADDITIONAL REPOSITORIES", f"{len(ARCHIVE)} ENTRIES")
    y = 76
    for name, text, stack in ARCHIVE:
        if plate.narrow:
            plate.text("f-ink", name, m, y + 14, 15, "head")
            baseline = plate.paragraph("f-soft", text, m, y + 36, plate.content_width, 12.5, "body", 19)
            plate.text("f-ink", stack, m, baseline, 10, "mono")
            y = baseline + 18
        else:
            plate.text("f-ink", name, m, y + 14, 15.5, "head")
            baseline = plate.paragraph("f-soft", text, m + 190, y + 14, 380, 12.5, "body", 19)
            plate.text("f-ink", stack, plate.width - m, y + 14, 10.5, "mono", "end")
            y = baseline + 8
        plate.add(f'<path class="s-rule hair" d="M{m} {number(y - 10)} H{plate.width - m}"/>')
    return plate.render(int(y - 4))


# --- experiment log ---------------------------------------------------------------------------

EXPERIMENTS = (
    ("001", (
        ("Topic", "Validation leakage in a Numerai Signals model"),
        ("Objective", "Check whether overlapping eras leaked labels into the validation folds."),
        ("Approach", "A 60-day target on weekly eras overlaps about 8.6 eras, so the 1-era embargo was widened to 9. Real Alpha was then compared across a single model, plain bagging and a liquidity-weighted ensemble."),
        ("Result", "The ensemble scored 0.004152 against 0.003187 for the single model, 30.3% higher, on the 150 most recent validation eras. Local scoring, zero stake."),
        ("Repository", "github.com/anirudhh206/Quant-Analysis-model"),
    )),
    ("002", (
        ("Topic", "Failure handling in an on-chain payment pipeline"),
        ("Objective", "Confirm that a failed payout returns the USDC to the wallet."),
        ("Approach", "29 devnet payments through quote, sign, verify, payout and receipt, with 12 failures induced."),
        ("Result", "All 12 induced failures were recovered or refunded. Verification to payout averaged 5 s. The rupee payout was simulated."),
        ("Repository", "Not public"),
    )),
)
EXPERIMENTS_ALT = "Experiment log. " + " ".join(
    f"Experiment {number_}. " + " ".join(f"{field}: {value}." for field, value in fields) for number_, fields in EXPERIMENTS
)


def entry(plate, number_, fields, x, y, width, label_width):
    plate.text("f-signal", f"EXPERIMENT / {number_}", x, y, 11, "label", tracking=1.2)
    y += 10
    plate.add(f'<path class="s-rule hair" d="M{x} {y} H{number(x + width)}"/>')
    y += 22
    stacked = plate.narrow
    for field, value in fields:
        plate.text("f-soft", field.upper(), x, y, 9.5, "label", tracking=1)
        if stacked:
            y = plate.paragraph("f-ink" if field == "Topic" else "f-soft", value, x, y + 17, width, 12.5, "body", 19) + 6
        else:
            end = plate.paragraph("f-ink" if field == "Topic" else "f-soft", value, x + label_width, y, width - label_width, 12.5, "body", 19)
            y = end + 8
    return y


def build_experiments(fonts, width):
    plate = Plate(fonts, width, EXPERIMENTS_ALT)
    m = plate.margin
    plate.header("EXPERIMENT LOG", f"{len(EXPERIMENTS)} ENTRIES")
    if plate.narrow:
        y = 82
        for number_, fields in EXPERIMENTS:
            y = entry(plate, number_, fields, m, y, plate.content_width, 0) + 14
        return plate.render(int(y - 6))
    gap = 36
    column = (plate.content_width - gap) / 2
    bottoms = []
    for index, (number_, fields) in enumerate(EXPERIMENTS):
        bottoms.append(entry(plate, number_, fields, m + index * (column + gap), 84, column, 78))
    return plate.render(int(max(bottoms) + 12))


# --- engineering environment ------------------------------------------------------------------

ENVIRONMENT = (
    ("PROGRAMMING", ("Rust", "TypeScript", "JavaScript", "Python", "C++", "Solidity")),
    ("BLOCKCHAIN", ("Solana", "Anchor", "Pinocchio", "Hardhat", "Chainlink")),
    ("SYSTEMS", ("Docker", "Kubernetes", "Git")),
    ("RESEARCH", ("NumPy", "pandas", "SciPy", "scikit-learn", "LightGBM", "MeTTa")),
    ("APPLICATION", ("Next.js", "Node.js")),
)
ENVIRONMENT_ALT = "Engineering environment, as used in public repositories. " + " ".join(
    f"{label.capitalize()}: {', '.join(items)}." for label, items in ENVIRONMENT
)


def build_environment(fonts, width):
    plate = Plate(fonts, width, ENVIRONMENT_ALT)
    m = plate.margin
    plate.header("ENGINEERING ENVIRONMENT", "AS USED IN PUBLIC REPOSITORIES")
    label_width = 0 if plate.narrow else 150
    y = 78
    for label, items in ENVIRONMENT:
        plate.text("f-soft", label, m, y + 12, 10, "label", tracking=1.2)
        if plate.narrow:
            y += 18
        start, line_y = m + label_width, y + 12
        x, first = start, True
        limit = plate.width - m
        for item in items:
            item_width = plate.measure(item, 12, "mono")
            if not first and x + 22 + item_width > limit:
                x, line_y, first = start, line_y + 20, True
            if not first:
                plate.add(f'<path class="s-rule" style="stroke-width:1" d="M{number(x + 11)} {line_y - 9} v11"/>')
                x += 22
            plate.text("f-ink", item, x, line_y, 12, "mono")
            x += item_width
            first = False
        y = line_y + 16
        plate.add(f'<path class="s-rule hair" d="M{m} {number(y)} H{plate.width - m}"/>')
        y += 14
    return plate.render(int(y - 4))


# --- open source header and footer -------------------------------------------------------------

def build_open_source(fonts, width):
    plate = Plate(fonts, width, "Open source. Pull requests opened in other projects, updated daily.")
    plate.header("OPEN SOURCE / UPSTREAM" if plate.narrow else "OPEN SOURCE / UPSTREAM CONTRIBUTIONS", "UPDATED DAILY")
    return plate.render(64)


def build_footer(fonts, width):
    plate = Plate(fonts, width, "Engineering, research, open source.")
    m = plate.margin
    plate.add(f'<path class="s-rule hair" d="M{m} 24 H{plate.width - m}"/><path class="s-crimson" style="stroke-width:2" d="M{m} 24 h36"/>')
    plate.text("f-ink", "ENGINEERING / RESEARCH / OPEN SOURCE", m, 52, 11 if plate.narrow else 12, "label", tracking=2.0 if plate.narrow else 2.6)
    return plate.render(70)
