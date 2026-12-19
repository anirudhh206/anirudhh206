//! Greedy block packing by compute unit price, the same ordering Solana's scheduler uses.

use crate::model::Transaction;

/// Splits the mempool into the transactions that fit in one block and those left waiting.
///
/// Highest compute unit price goes first; ties go to whoever arrived first (lower issue
/// number). A transaction that doesn't fit is skipped, and smaller ones behind it can
/// still fill the remaining space.
pub fn pack(mempool: Vec<Transaction>, capacity: u64) -> (Vec<Transaction>, Vec<Transaction>) {
    let mut ordered = mempool;
    ordered.sort_by(|a, b| {
        b.tier
            .compute_unit_price()
            .cmp(&a.tier.compute_unit_price())
            .then(a.issue.cmp(&b.issue))
    });

    let mut remaining = capacity;
    let (mut included, mut waiting) = (Vec::new(), Vec::new());
    for tx in ordered {
        if tx.compute_units <= remaining {
            remaining -= tx.compute_units;
            included.push(tx);
        } else {
            waiting.push(tx);
        }
    }
    waiting.sort_by_key(|tx| tx.issue);
    (included, waiting)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::model::FeeTier;

    fn tx(issue: u64, tier: FeeTier, compute_units: u64) -> Transaction {
        Transaction { issue, user: format!("user{issue}"), tier, compute_units }
    }

    fn issues(txs: &[Transaction]) -> Vec<u64> {
        txs.iter().map(|t| t.issue).collect()
    }

    #[test]
    fn higher_price_wins_the_space() {
        let (included, waiting) = pack(vec![tx(1, FeeTier::Low, 100), tx(2, FeeTier::Max, 100)], 100);
        assert_eq!(issues(&included), vec![2]);
        assert_eq!(issues(&waiting), vec![1]);
    }

    #[test]
    fn ties_go_to_earlier_arrival() {
        let (included, _) = pack(vec![tx(9, FeeTier::High, 100), tx(3, FeeTier::High, 100)], 100);
        assert_eq!(issues(&included), vec![3]);
    }

    #[test]
    fn smaller_transaction_fills_space_a_larger_one_cannot() {
        let mempool = vec![tx(1, FeeTier::Max, 80), tx(2, FeeTier::High, 50), tx(3, FeeTier::Low, 20)];
        let (included, waiting) = pack(mempool, 100);
        assert_eq!(issues(&included), vec![1, 3]);
        assert_eq!(issues(&waiting), vec![2]);
    }

    #[test]
    fn exact_fit_is_included() {
        let (included, waiting) = pack(vec![tx(1, FeeTier::Low, 100)], 100);
        assert_eq!(issues(&included), vec![1]);
        assert!(waiting.is_empty());
    }

    #[test]
    fn never_exceeds_capacity() {
        let mempool: Vec<Transaction> = (0..40)
            .map(|i| tx(i, FeeTier::ALL[(i % 4) as usize], 50_000 + (i % 5) * 50_000))
            .collect();
        let (included, waiting) = pack(mempool, 600_000);
        assert!(included.iter().map(|t| t.compute_units).sum::<u64>() <= 600_000);
        assert_eq!(included.len() + waiting.len(), 40);
    }

    #[test]
    fn empty_mempool_gives_empty_block() {
        let (included, waiting) = pack(Vec::new(), 100);
        assert!(included.is_empty() && waiting.is_empty());
    }
}
