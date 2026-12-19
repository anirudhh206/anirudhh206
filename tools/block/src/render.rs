//! Draws the latest block as a self-contained SVG in the profile's furnace palette.

use crate::model::{ChainState, FeeTier, Transaction, BLOCK_CAPACITY_CU};

const WIDTH: f64 = 1280.0;
const HEIGHT: f64 = 330.0;
const LEFT: f64 = 64.0;
const TRACK_Y: f64 = 104.0;
const TRACK_H: f64 = 120.0;

const VOID: &str = "#000000";
const EDGE: &str = "#2B130C";
const COLD: &str = "#4F4541";
const ASH: &str = "#8C7F78";
const BODY: &str = "#D2C6BD";
const WHITE_HOT: &str = "#FFF3DF";
const SANS: &str = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif";

/// Bar colour and label colour per fee: the more someone paid, the hotter the bar.
fn tier_colors(tier: FeeTier) -> (&'static str, &'static str) {
    match tier {
        FeeTier::Low => ("#9A2A0C", WHITE_HOT),
        FeeTier::Medium => ("#FF5A1F", VOID),
        FeeTier::High => ("#FFB627", VOID),
        FeeTier::Max => (WHITE_HOT, VOID),
    }
}

fn escape(text: &str) -> String {
    text.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;").replace('"', "&quot;")
}

pub fn thousands(value: u64) -> String {
    let digits = value.to_string();
    let mut out = String::new();
    for (i, ch) in digits.chars().enumerate() {
        if i > 0 && (digits.len() - i).is_multiple_of(3) {
            out.push(',');
        }
        out.push(ch);
    }
    out
}

fn plural(count: u64, one: &str, many: &str) -> String {
    format!("{} {}", thousands(count), if count == 1 { one } else { many })
}

/// Fits `@user` into a bar of the given width, shortening with an ellipsis when needed.
fn bar_label(user: &str, bar_width: f64) -> Option<String> {
    const CHAR_W: f64 = 9.5;
    let room = ((bar_width - 20.0) / CHAR_W).floor() as usize;
    let full = format!("@{user}");
    if room >= full.chars().count() {
        Some(full)
    } else if room >= 4 {
        Some(format!("{}…", full.chars().take(room - 1).collect::<String>()))
    } else {
        None
    }
}

fn transaction_bar(tx: &Transaction, x: f64, track_w: f64, index: usize) -> (String, f64) {
    let width = tx.compute_units as f64 / BLOCK_CAPACITY_CU as f64 * track_w;
    let (fill, ink) = tier_colors(tx.tier);
    let delay = 0.2 + index as f64 * 0.12;
    let mut svg = format!(
        r#"<rect class="tx" x="{:.1}" y="{TRACK_Y}" width="{:.1}" height="{TRACK_H}" rx="6" style="--c:{fill};animation-delay:{delay:.2}s"/>"#,
        x + 2.0,
        width - 4.0
    );
    if let Some(label) = bar_label(&tx.user, width) {
        svg.push_str(&format!(
            r#"<text x="{:.1}" y="{}" font-family="{SANS}" font-size="16" font-weight="700" fill="{ink}">{}</text>"#,
            x + 14.0,
            TRACK_Y + 30.0,
            escape(&label)
        ));
        svg.push_str(&format!(
            r#"<text x="{:.1}" y="{}" font-family="{SANS}" font-size="14" fill="{ink}" fill-opacity=".75">{} fee</text>"#,
            x + 14.0,
            TRACK_Y + TRACK_H - 16.0,
            tx.tier.name()
        ));
    }
    (svg, width)
}

pub fn block_svg(state: &ChainState) -> String {
    let track_w = WIDTH - 2.0 * LEFT;
    let block = &state.latest_block;

    let mut bars = String::new();
    let mut x = LEFT;
    for (index, tx) in block.transactions.iter().enumerate() {
        let (svg, width) = transaction_bar(tx, x, track_w, index);
        bars.push_str(&svg);
        x += width;
    }

    let heading = if block.height == 0 { "Genesis".to_string() } else { format!("Block {}", block.height) };
    let usage = format!(
        "{} of {} compute units",
        thousands(block.used_compute_units()),
        thousands(BLOCK_CAPACITY_CU)
    );
    let empty_hint = if block.transactions.is_empty() {
        format!(
            r#"<text x="{}" y="{}" text-anchor="middle" font-family="{SANS}" font-size="20" fill="{ASH}">Empty. Send the first transaction.</text>"#,
            WIDTH / 2.0,
            TRACK_Y + TRACK_H / 2.0 + 7.0
        )
    } else {
        String::new()
    };
    let summary = format!(
        "{} packed for {}. {} in the mempool.",
        plural(state.transactions_packed, "transaction", "transactions"),
        plural(state.players.len() as u64, "person", "people"),
        plural(state.mempool.len() as u64, "transaction waiting", "transactions waiting")
    );
    let title = format!("{heading}: {usage}. {summary}");

    format!(
        r##"<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="{title_attr}">
<title>{title_attr}</title>
<style>.tx{{fill:#5C1608;animation:ignite .5s ease-out both}}@keyframes ignite{{0%{{fill:#5C1608}}45%{{fill:#FFFFFF}}100%{{fill:var(--c)}}}}@media (prefers-reduced-motion: reduce){{.tx{{animation:none;fill:var(--c)}}}}</style>
<rect width="{WIDTH}" height="{HEIGHT}" rx="20" fill="{VOID}" stroke="{EDGE}" stroke-width="1.5"/>
<text x="{LEFT}" y="68" font-family="{SANS}" font-size="32" font-weight="800" fill="{WHITE_HOT}">{heading}</text>
<text x="{right}" y="68" text-anchor="end" font-family="{SANS}" font-size="18" fill="{ASH}">{usage}</text>
<rect x="{LEFT}" y="{TRACK_Y}" width="{track_w}" height="{TRACK_H}" rx="8" fill="none" stroke="{COLD}" stroke-width="1.5" stroke-dasharray="6 6"/>
{bars}{empty_hint}
<text x="{LEFT}" y="{summary_y}" font-family="{SANS}" font-size="18" fill="{BODY}">{summary}</text>
</svg>
"##,
        title_attr = escape(&title),
        right = WIDTH - LEFT,
        summary_y = TRACK_Y + TRACK_H + 52.0,
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::model::Block;

    fn state_with(transactions: Vec<Transaction>) -> ChainState {
        ChainState {
            latest_block: Block { height: 3, transactions },
            transactions_packed: 4,
            ..ChainState::default()
        }
    }

    #[test]
    fn empty_genesis_invites_first_transaction() {
        let svg = block_svg(&ChainState::default());
        assert!(svg.contains(">Genesis<"));
        assert!(svg.contains("Empty. Send the first transaction."));
        assert!(svg.contains("0 of 600,000 compute units"));
    }

    #[test]
    fn draws_one_bar_per_transaction_with_names() {
        let svg = block_svg(&state_with(vec![
            Transaction { issue: 1, user: "alice".into(), tier: FeeTier::Max, compute_units: 250_000 },
            Transaction { issue: 2, user: "bob".into(), tier: FeeTier::Low, compute_units: 250_000 },
        ]));
        assert_eq!(svg.matches(r#"class="tx""#).count(), 2);
        assert!(svg.contains("@alice") && svg.contains("@bob"));
        assert!(svg.contains("Block 3"));
        assert!(svg.contains("500,000 of 600,000 compute units"));
        assert!(svg.contains("4 transactions packed for 0 people. 0 transactions waiting in the mempool."));
    }

    #[test]
    fn long_names_are_shortened_to_fit() {
        assert_eq!(bar_label("alice", 400.0).as_deref(), Some("@alice"));
        let short = bar_label("averyveryverylongusername", 120.0).expect("some label");
        assert!(short.ends_with('…') && short.chars().count() <= 10);
        assert_eq!(bar_label("alice", 40.0), None);
    }

    #[test]
    fn escapes_markup() {
        assert_eq!(escape(r#"<a href="x">&"#), "&lt;a href=&quot;x&quot;&gt;&amp;");
    }

    #[test]
    fn formats_thousands_and_plurals() {
        assert_eq!(thousands(0), "0");
        assert_eq!(thousands(600_000), "600,000");
        assert_eq!(thousands(1_234_567), "1,234,567");
        assert_eq!(plural(1, "person", "people"), "1 person");
        assert_eq!(plural(2, "person", "people"), "2 people");
    }
}
