"""Ashlar plate: a plain-English rule becomes a fixed on-chain program the agent cannot sign for.

Structure comes from Ashlar's README: a compiler fixes the step sequence, five on-chain gates
enforce it in order, every step writes an attestation, an independent verifier re-checks the
chain, and the AI agent is advisory only.
"""
from .kit import NARROW_WIDTH, Plate, number

HEIGHT = 282
# Computer Modern keeps TeX quote glyphs: two backticks open a double quote, " closes it.
RULE = "``pay every approved invoice every Friday\""
GATES = ["Fetch", "Compliance", "Approval", "Guardrail", "Settle"]
GATE_FIRST_X, GATE_PITCH = 196, 118
COMPILER_X, PIPE_Y = 70, 132
ATTEST_Y = 232
AGENT_X, AGENT_Y = 600, 50
VERIFIER_X = 774
ALT = ("Ashlar: a plain-English rule is compiled into a fixed program. Five on-chain gates, Fetch, "
       "Compliance, Approval, Guardrail and Settle, run in order and each writes an attestation. "
       "The AI agent advises but cannot sign. A standalone verifier re-checks the attestation chain.")


def gate_marks(x):
    return f"M{x - 7} {PIPE_Y - 13} V{PIPE_Y + 13} M{x + 7} {PIPE_Y - 13} V{PIPE_Y + 13}"


def build(theme, fonts):
    plate = Plate(theme, fonts, HEIGHT, ALT)
    plate.arrow_markers()
    plate.style(
        ".flow{stroke-dasharray:3 5;animation:march 1.4s linear infinite}"
        ".advice{stroke-dasharray:3 4}"
        "@keyframes march{to{stroke-dashoffset:-8}}"
    )
    xs = [GATE_FIRST_X + i * GATE_PITCH for i in range(len(GATES))]

    plate.text("f-ink", RULE, 24, 34, 25, face="display")
    plate.add(f'<path class="s-muted hair" d="M{COMPILER_X} 46 V{PIPE_Y - 12}"/>')
    plate.add(f'<circle class="f-ink" cx="{COMPILER_X}" cy="{PIPE_Y}" r="5.5"/>')
    plate.text("f-ink", "Compiler", COMPILER_X, PIPE_Y + 36, 20, "middle", "display")

    previous = COMPILER_X + 6
    for x in xs:
        plate.add(f'<path class="flow s-muted thin" d="M{previous + 4} {PIPE_Y} H{x - 12}" marker-end="url(#head-muted)"/>')
        previous = x + 8
    for x, name in zip(xs, GATES):
        guardrail = name == "Guardrail"
        plate.add(f'<path class="{"s-bid" if guardrail else "s-ink"} thin round" d="{gate_marks(x)}"/>')
        plate.text("f-ink", name, x, PIPE_Y + 40, 20, "middle", "display")
    plate.text("f-muted", "spend caps, allowlists", xs[3], PIPE_Y + 58, 11, "middle")

    plate.add(f'<circle class="advice s-ask thin" cx="{AGENT_X}" cy="{AGENT_Y}" r="13" stroke-dasharray="3 4"/>')
    plate.text("f-ink", "AI agent", AGENT_X + 24, AGENT_Y + 6, 20, face="display")
    plate.add(f'<path class="advice s-ask thin" d="M{AGENT_X} {AGENT_Y + 14} V{PIPE_Y - 26}"/>')
    plate.add(f'<path class="s-ask thin round" d="M{AGENT_X - 8} {PIPE_Y - 24} H{AGENT_X + 8}"/>')
    plate.text("f-ask", "advises, cannot sign", AGENT_X + 14, PIPE_Y - 44, 11)

    plate.add(f'<path class="s-grid hair" d="M{xs[0]} {ATTEST_Y} H{xs[-1]}"/>')
    for x in xs:
        plate.add(f'<rect class="f-bid" x="{number(x - 4.5)}" y="{ATTEST_Y - 4.5}" width="9" height="9"/>')
    plate.text("f-bid", "one attestation per step", 24, ATTEST_Y + 4, 11)
    plate.add(f'<path class="s-bid thin" d="M{xs[-1] + 14} {ATTEST_Y} H{VERIFIER_X - 14}" marker-end="url(#head-bid)"/>')
    plate.add(f'<circle class="s-bid thin" cx="{VERIFIER_X}" cy="{ATTEST_Y}" r="8"/>')
    plate.add(f'<circle class="f-bid" cx="{VERIFIER_X}" cy="{ATTEST_Y}" r="2.8"/>')
    plate.text("f-ink", "Verifier", VERIFIER_X, ATTEST_Y + 36, 20, "middle", "display")
    plate.text("f-muted", "no login needed", VERIFIER_X, ATTEST_Y - 18, 11, "middle")
    return plate.render()


NARROW_HEIGHT = 440
FLOW_X, FIRST_GATE_Y, GATE_PITCH_Y = 20, 156, 46
SQUARE_X = 296


def build_narrow(theme, fonts):
    plate = Plate(theme, fonts, NARROW_HEIGHT, ALT, NARROW_WIDTH)
    plate.arrow_markers()
    plate.style(
        ".flow{stroke-dasharray:3 5;animation:march 1.4s linear infinite}"
        ".advice{stroke-dasharray:3 4}"
        "@keyframes march{to{stroke-dashoffset:-8}}"
    )
    ys = [FIRST_GATE_Y + i * GATE_PITCH_Y for i in range(len(GATES))]
    compiler_y, agent_y = 64, 108

    plate.text("f-ink", RULE, 8, 24, plate.fit_size(RULE, NARROW_WIDTH - 16, 17, "display"), face="display")
    plate.add(f'<path class="s-muted hair" d="M{FLOW_X} 34 V{compiler_y - 11}"/>')
    plate.add(f'<circle class="f-ink" cx="{FLOW_X}" cy="{compiler_y}" r="5.5"/>')
    plate.text("f-ink", "Compiler", FLOW_X + 24, compiler_y + 6, 19, face="display")

    plate.add(f'<circle class="advice s-ask thin" cx="236" cy="{agent_y}" r="11"/>')
    plate.text("f-ink", "AI agent", 254, agent_y + 5, 17, face="display")
    plate.add(f'<path class="advice s-ask thin" d="M224 {agent_y} H{FLOW_X + 30}"/>')
    plate.add(f'<path class="s-ask thin round" d="M{FLOW_X + 26} {agent_y - 8} V{agent_y + 8}"/>')
    plate.text("f-ask", "advises, cannot sign", 124, agent_y - 12, 11, "middle")

    plate.add(f'<path class="flow s-muted thin" d="M{FLOW_X} {compiler_y + 12} V{ys[0] - 20}" marker-end="url(#head-muted)"/>')
    for top, bottom in zip(ys, ys[1:]):
        plate.add(f'<path class="flow s-muted thin" d="M{FLOW_X} {top + 14} V{bottom - 18}" marker-end="url(#head-muted)"/>')
    for y, name in zip(ys, GATES):
        guardrail = name == "Guardrail"
        plate.add(f'<path class="{"s-bid" if guardrail else "s-ink"} thin round" d="M{FLOW_X - 12} {y - 6} H{FLOW_X + 12} M{FLOW_X - 12} {y + 6} H{FLOW_X + 12}"/>')
        plate.text("f-ink", name, FLOW_X + 28, y + 6, 20, face="display")
        name_end = FLOW_X + 28 + plate.fonts.display.width(name, 20)
        plate.add(f'<path class="s-grid hair" d="M{number(name_end + 10)} {y} H{SQUARE_X - 10}"/>')
        plate.add(f'<rect class="f-bid" x="{SQUARE_X - 4.5}" y="{y - 4.5}" width="9" height="9"/>')
    plate.text("f-muted", "spend caps, allowlists", FLOW_X + 28, ys[3] + 22, 11)
    plate.text("f-bid", "attestation per step", NARROW_WIDTH - 8, ys[0] - 16, 11, "end")

    verifier_y = ys[-1] + 54
    plate.add(f'<path class="s-bid thin" d="M{SQUARE_X} {ys[-1] + 12} V{verifier_y - 14}" marker-end="url(#head-bid)"/>')
    plate.add(f'<circle class="s-bid thin" cx="{SQUARE_X}" cy="{verifier_y}" r="8"/>')
    plate.add(f'<circle class="f-bid" cx="{SQUARE_X}" cy="{verifier_y}" r="2.8"/>')
    plate.text("f-ink", "Verifier", SQUARE_X - 20, verifier_y + 2, 20, "end", "display")
    plate.text("f-muted", "no login needed", SQUARE_X - 20, verifier_y + 18, 11, "end")
    return plate.render()
