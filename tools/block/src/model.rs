//! Chain state persisted between workflow runs.

use serde::{Deserialize, Serialize};
use std::collections::BTreeSet;

/// Compute units a block can hold. Small on purpose so fees matter with a handful of players.
pub const BLOCK_CAPACITY_CU: u64 = 600_000;

/// How much a visitor chose to pay. Ordered cheapest to most expensive.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum FeeTier {
    Low,
    Medium,
    High,
    Max,
}

impl FeeTier {
    pub const ALL: [FeeTier; 4] = [FeeTier::Low, FeeTier::Medium, FeeTier::High, FeeTier::Max];

    pub fn parse(raw: &str) -> Option<FeeTier> {
        match raw.trim().to_ascii_lowercase().as_str() {
            "low" => Some(FeeTier::Low),
            "medium" => Some(FeeTier::Medium),
            "high" => Some(FeeTier::High),
            "max" => Some(FeeTier::Max),
            _ => None,
        }
    }

    /// Compute unit price in micro-lamports, the value Solana's scheduler orders by.
    pub fn compute_unit_price(self) -> u64 {
        match self {
            FeeTier::Low => 1,
            FeeTier::Medium => 1_000,
            FeeTier::High => 100_000,
            FeeTier::Max => 10_000_000,
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            FeeTier::Low => "low",
            FeeTier::Medium => "medium",
            FeeTier::High => "high",
            FeeTier::Max => "max",
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Transaction {
    pub issue: u64,
    pub user: String,
    pub tier: FeeTier,
    pub compute_units: u64,
}

impl Transaction {
    /// Compute units are derived from the issue number so every run reproduces the same block.
    pub fn new(issue: u64, user: String, tier: FeeTier) -> Transaction {
        let mixed = issue.wrapping_mul(0x9E37_79B9_7F4A_7C15) >> 59; // 0..=31
        let compute_units = 50_000 + (mixed % 5) * 50_000; // 50k..=250k
        Transaction { issue, user, tier, compute_units }
    }
}

#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Block {
    pub height: u64,
    pub transactions: Vec<Transaction>,
}

impl Block {
    pub fn used_compute_units(&self) -> u64 {
        self.transactions.iter().map(|tx| tx.compute_units).sum()
    }
}

#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct ChainState {
    pub latest_block: Block,
    pub mempool: Vec<Transaction>,
    pub transactions_packed: u64,
    pub players: BTreeSet<String>,
}

/// GitHub logins are 1-39 characters of ASCII letters, digits and single hyphens.
pub fn is_valid_login(login: &str) -> bool {
    (1..=39).contains(&login.len())
        && login.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-')
        && !login.starts_with('-')
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_tiers_case_insensitively_and_rejects_others() {
        assert_eq!(FeeTier::parse(" High "), Some(FeeTier::High));
        assert_eq!(FeeTier::parse("MAX"), Some(FeeTier::Max));
        assert_eq!(FeeTier::parse("free"), None);
        assert_eq!(FeeTier::parse(""), None);
    }

    #[test]
    fn prices_rise_with_tier() {
        let prices: Vec<u64> = FeeTier::ALL.iter().map(|t| t.compute_unit_price()).collect();
        assert!(prices.windows(2).all(|pair| pair[0] < pair[1]));
    }

    #[test]
    fn compute_units_stay_in_range_and_are_deterministic() {
        for issue in 0..500 {
            let tx = Transaction::new(issue, "a".into(), FeeTier::Low);
            assert!((50_000..=250_000).contains(&tx.compute_units));
            assert_eq!(tx.compute_units % 50_000, 0);
            assert_eq!(tx, Transaction::new(issue, "a".into(), FeeTier::Low));
        }
    }

    #[test]
    fn validates_github_logins() {
        assert!(is_valid_login("anirudhh206"));
        assert!(is_valid_login("a-b"));
        assert!(!is_valid_login(""));
        assert!(!is_valid_login("-lead"));
        assert!(!is_valid_login("<script>"));
        assert!(!is_valid_login(&"a".repeat(40)));
    }
}
