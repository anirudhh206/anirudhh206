"""Project plates: category and status in the header, a title, a short description, the stack, one
diagram and a factual note. Every claim here comes from the project's own README, its repository or
the owner's brief; where something cannot be verified the plate says so.
"""
from dataclasses import dataclass
from typing import Callable, Optional

from . import diagrams
from .kit import Plate, number

WIDE_TEXT_WIDTH = 340
WIDE_DIAGRAM_X = 412


@dataclass(frozen=True)
class Project:
    key: str
    title: str
    category: str
    category_short: str
    status: str
    ongoing: bool
    description: str
    stack: tuple
    diagram: Callable
    diagram_alt: str
    note: str
    link: Optional[str]
    link_text: str


PROJECTS = {
    project.key: project
    for project in (
        Project(
            key="auron", title="Auron",
            category="Blockchain / financial infrastructure", category_short="Blockchain / finance",
            status="DEVNET", ongoing=False,
            description="Programmable stablecoin settlement infrastructure on Solana, connecting on-chain assets to local payment rails.",
            stack=("Solana", "TypeScript", "Next.js", "Anchor", "Supabase"),
            diagram=diagrams.auron,
            diagram_alt="Payment path from stablecoin, through settlement on Solana and payment orchestration, to local rails. A failed payout is refunded on-chain.",
            note="Devnet run, June 2026: 29 payments through the full pipeline, 5 s average from verification to payout, "
                 "12 induced failures, all recovered or refunded. The rupee payout step is simulated until the payout partner approves business verification.",
            link="https://auron-mocha.vercel.app", link_text="auron-mocha.vercel.app",
        ),
        Project(
            key="ashlar", title="Ashlar",
            category="AI agents / financial workflows", category_short="AI agents / workflows",
            status="DEVNET", ongoing=False,
            description="Compiles a plain-English rule into a fixed on-chain program with spend caps. "
                        "The AI agent advises and cannot sign; a standalone verifier re-checks every step against the ledger.",
            stack=("TypeScript", "Rust", "Anchor", "Solana"),
            diagram=diagrams.ashlar,
            diagram_alt="A plain-English rule is compiled into a fixed program. Five on-chain gates run in order, Fetch, Compliance, Approval, Guardrail and Settle, then a standalone verifier checks the attestations. The AI agent advises and cannot sign.",
            note="Runs on Solana devnet: all five gates complete and the verifier passes every attested step.",
            link="https://github.com/anirudhh206/Ashlar", link_text="github.com/anirudhh206/Ashlar",
        ),
        Project(
            key="xypher", title="Xypher",
            category="Confidential computation / DeFi credit", category_short="Confidential compute / DeFi",
            status="TESTNET", ongoing=False,
            description="Credit scoring for DeFi lending, computed inside secure hardware and published on-chain as attestations.",
            stack=("TypeScript", "Solidity", "Chainlink"),
            diagram=diagrams.xypher,
            diagram_alt="Position and bank data enter a hardware enclave; only an attested credit tier leaves it. Maximum loan to value by tier: Sovereign 90%, Assured 80%, Verified 70%, Building 60%, Restricted ineligible, against 66% on Aave v3.",
            note="Built for the Chainlink Convergence Hackathon 2026, on Ethereum Sepolia. Tier limits are the protocol's design parameters.",
            link="https://github.com/anirudhh206/Xypher", link_text="github.com/anirudhh206/Xypher",
        ),
        Project(
            key="quant", title="Quantitative research",
            category="Quantitative finance / computational research", category_short="Quantitative finance",
            status="RESEARCH", ongoing=False,
            description="A Numerai Signals model. Validation leakage was found and closed by widening the embargo from 1 to 9 eras; "
                        "a liquidity-weighted ensemble then scored higher real Alpha than the single model.",
            stack=("Python", "LightGBM", "NumPy", "pandas", "SciPy"),
            diagram=diagrams.quant,
            diagram_alt="Real Alpha on the 150 most recent validation eras: single model 0.003187, plain bagging 0.003207, liquidity-weighted ensemble 0.004152, which is 30.3 percent above the single model.",
            note="Alpha is computed locally with Numerai's published scoring code on validation eras, at zero stake. These are not live payouts.",
            link="https://github.com/anirudhh206/Quant-Analysis-model", link_text="github.com/anirudhh206/Quant-Analysis-model",
        ),
        Project(
            key="netblock", title="NetBlock",
            category="Security engineering / network intelligence", category_short="Security / network intelligence",
            status="ONGOING, UNIVERSITY PROJECT", ongoing=True,
            description="A network-device behavioral anomaly detection system designed to identify abnormal patterns in network "
                        "infrastructure through traffic analysis, telemetry, statistical methods and machine learning.",
            stack=("Python", "Docker", "Machine learning", "Network telemetry"),
            diagram=diagrams.netblock,
            diagram_alt="An illustrative network topology with one device flagged for anomalous behavior. It is a schematic, not measured data.",
            note="In development. The architecture is a design; no detection results are claimed.",
            link=None, link_text="No public repository",
        ),
    )
}


def project_alt(project):
    parts = [
        f"{project.title}. {project.category}. Status: {project.status.lower()}.",
        project.description, f"Stack: {', '.join(project.stack)}.", project.diagram_alt, project.note,
    ]
    return " ".join(parts)


def status_marker(plate, project, x_text, baseline, anchor):
    """A dot and the status text; the dot pulses only for work that is still in progress."""
    text_width = plate.measure(project.status, 10.5, "mono", 0.6)
    start = x_text - text_width if anchor == "end" else x_text
    dot_x, dot_y = start - 12, baseline - 3.5
    if project.ongoing:
        plate.add(f'<circle class="ping s-crimson" cx="{number(dot_x)}" cy="{number(dot_y)}" r="6" style="stroke-width:1"/>')
        plate.add(f'<circle class="live f-crimson" cx="{number(dot_x)}" cy="{number(dot_y)}" r="3.5"/>')
    else:
        plate.add(f'<circle class="s-soft" cx="{number(dot_x)}" cy="{number(dot_y)}" r="3.2" style="stroke-width:1.3"/>')
    plate.text("f-soft", project.status, start, baseline, 10.5, "mono", tracking=0.6)


def stack_block(plate, stack, x, baseline, width, size, leading):
    plate.add(f'<rect class="f-crimson" x="{x}" y="{baseline - 7}" width="4" height="1.6"/>')
    return plate.paragraph("f-ink", " / ".join(stack), x + 12, baseline, width - 12, size, "mono", leading)


def link_line(plate, project, x, baseline, anchor="start", size=10.5):
    cls = "f-signal" if project.link else "f-soft"
    plate.text(cls, project.link_text, x, baseline, size, "mono", anchor)


def build_wide(plate, project):
    m = plate.margin
    plate.header(project.category.upper())
    status_marker(plate, project, plate.width - m, 32, "end")
    plate.text("f-ink", project.title, m, 100, 34, "title", tracking=-0.4)
    description_end = plate.paragraph("f-soft", project.description, m, 134, WIDE_TEXT_WIDTH, 13.5, "body", 21)
    stack_end = stack_block(plate, project.stack, m, description_end + 8, WIDE_TEXT_WIDTH, 10.5, 17)
    diagram_end = project.diagram(plate, WIDE_DIAGRAM_X, 82, plate.width - m - WIDE_DIAGRAM_X)
    note_top = max(stack_end, diagram_end) + 4
    plate.add(f'<path class="s-rule hair" d="M{m} {number(note_top)} H{plate.width - m}"/>')
    link_width = plate.measure(project.link_text, 10.5, "mono")
    note_width = min(560, plate.content_width - link_width - 28)
    note_end = plate.paragraph("f-soft", project.note, m, note_top + 24, note_width, 11.5, "body", 18)
    link_line(plate, project, plate.width - m, note_top + 24, "end")
    return note_end + 8


def build_narrow(plate, project):
    m = plate.margin
    width = plate.content_width
    plate.header(project.category_short.upper())
    status_marker(plate, project, m + 14, 76, "start")
    plate.text("f-ink", project.title, m, 120, 28, "title", tracking=-0.3)
    description_end = plate.paragraph("f-soft", project.description, m, 150, width, 13, "body", 20)
    stack_end = stack_block(plate, project.stack, m, description_end + 6, width, 10, 16)
    diagram_end = project.diagram(plate, m, stack_end + 16, width)
    note_top = diagram_end + 2
    plate.add(f'<path class="s-rule hair" d="M{m} {number(note_top)} H{plate.width - m}"/>')
    note_end = plate.paragraph("f-soft", project.note, m, note_top + 22, width, 11, "body", 17)
    link_line(plate, project, m, note_end + 4, size=9.5)
    return note_end + 24


def build(fonts, width, key):
    project = PROJECTS[key]
    plate = Plate(fonts, width, project_alt(project))
    height = build_narrow(plate, project) if plate.narrow else build_wide(plate, project)
    return plate.render(int(height))
