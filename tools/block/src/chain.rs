//! One workflow run: accept new submissions, produce a block, and say what happened to each.

use crate::model::{is_valid_login, ChainState, FeeTier, Transaction, BLOCK_CAPACITY_CU};
use crate::render::thousands;
use crate::scheduler::pack;
use serde::{Deserialize, Serialize};

pub const TITLE_PREFIX: &str = "tx|";

/// An open issue as listed by `gh issue list`.
#[derive(Debug, Clone, Deserialize)]
pub struct Submission {
    pub issue: u64,
    pub user: String,
    pub title: String,
}

/// A comment to post on an issue.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Notice {
    pub issue: u64,
    pub message: String,
}

pub fn step(state: &mut ChainState, mut submissions: Vec<Submission>) -> Vec<Notice> {
    submissions.sort_by_key(|s| s.issue);
    let mut notices = Vec::new();
    let mut accepted = Vec::new();

    for submission in submissions {
        match admit(state, &submission) {
            Ok(tx) => {
                state.players.insert(tx.user.clone());
                accepted.push(tx.issue);
                state.mempool.push(tx);
            }
            Err(Some(message)) => notices.push(Notice { issue: submission.issue, message }),
            Err(None) => {} // already in the mempool from an earlier run; nothing new to say
        }
    }

    if state.mempool.is_empty() {
        return notices;
    }

    let previously_waiting: Vec<u64> = state
        .mempool
        .iter()
        .map(|tx| tx.issue)
        .filter(|issue| !accepted.contains(issue))
        .collect();
    let (included, waiting) = pack(std::mem::take(&mut state.mempool), BLOCK_CAPACITY_CU);
    let height = state.latest_block.height + 1;
    let block_size = included.len();

    for (position, tx) in included.iter().enumerate() {
        let message = if previously_waiting.contains(&tx.issue) {
            format!("Landed in block {height} after waiting in the mempool.")
        } else {
            included_message(tx, height, position + 1, block_size)
        };
        notices.push(Notice { issue: tx.issue, message });
    }
    for tx in waiting.iter().filter(|tx| accepted.contains(&tx.issue)) {
        notices.push(Notice {
            issue: tx.issue,
            message: format!(
                "Waiting in the mempool. Higher-fee transactions filled block {height}, so yours \
                 goes into a later block. I'll comment here when it lands."
            ),
        });
    }

    state.transactions_packed += block_size as u64;
    state.latest_block.height = height;
    state.latest_block.transactions = included;
    state.mempool = waiting;
    notices.sort_by_key(|n| n.issue);
    notices
}

/// `Ok` admits the transaction, `Err(Some)` rejects it with a reason, `Err(None)` ignores a re-run.
fn admit(state: &ChainState, submission: &Submission) -> Result<Transaction, Option<String>> {
    if state.mempool.iter().any(|tx| tx.issue == submission.issue) {
        return Err(None);
    }
    let tier = submission
        .title
        .strip_prefix(TITLE_PREFIX)
        .and_then(FeeTier::parse)
        .ok_or_else(|| {
            Some("The title has to be tx|low, tx|medium, tx|high or tx|max. Use one of the fee links on the profile.".to_string())
        })?;
    if !is_valid_login(&submission.user) {
        return Err(Some("That account name can't be drawn on the block.".to_string()));
    }
    if let Some(pending) = state.mempool.iter().find(|tx| tx.user == submission.user) {
        return Err(Some(format!(
            "You already have a transaction waiting in the mempool (#{}). One pending transaction per person.",
            pending.issue
        )));
    }
    Ok(Transaction::new(submission.issue, submission.user.clone(), tier))
}

fn included_message(tx: &Transaction, height: u64, position: usize, block_size: usize) -> String {
    format!(
        "Packed into block {height}, position {position} of {block_size}. You paid the {} price \
         ({} micro-lamports per compute unit) for {} compute units.",
        tx.tier.name(),
        thousands(tx.tier.compute_unit_price()),
        thousands(tx.compute_units)
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    fn submit(issue: u64, user: &str, tier: &str) -> Submission {
        Submission { issue, user: user.into(), title: format!("{TITLE_PREFIX}{tier}") }
    }

    #[test]
    fn first_transaction_produces_block_one() {
        let mut state = ChainState::default();
        let notices = step(&mut state, vec![submit(1, "alice", "low")]);
        assert_eq!(state.latest_block.height, 1);
        assert_eq!(state.latest_block.transactions.len(), 1);
        assert_eq!(state.transactions_packed, 1);
        assert!(notices[0].message.starts_with("Packed into block 1, position 1 of 1"));
    }

    #[test]
    fn rejects_bad_title_without_touching_chain() {
        let mut state = ChainState::default();
        let notices = step(&mut state, vec![submit(1, "alice", "free")]);
        assert_eq!(state, ChainState::default());
        assert!(notices[0].message.starts_with("The title has to be"));
    }

    #[test]
    fn rejects_invalid_login() {
        let mut state = ChainState::default();
        let notices = step(&mut state, vec![submit(1, "<b>", "max")]);
        assert_eq!(state.latest_block.height, 0);
        assert!(notices[0].message.contains("can't be drawn"));
    }

    fn pending(issue: u64, user: &str, tier: FeeTier, compute_units: u64) -> Transaction {
        Transaction { issue, user: user.into(), tier, compute_units }
    }

    #[test]
    fn one_pending_transaction_per_person() {
        let mut state = ChainState::default();
        // bigger than a whole block, so it can never leave the mempool
        state.mempool.push(pending(20, "alice", FeeTier::Low, BLOCK_CAPACITY_CU + 1));
        let notices = step(&mut state, vec![submit(21, "alice", "high")]);
        let reply = notices.iter().find(|n| n.issue == 21).expect("alice told");
        assert!(reply.message.contains("already have a transaction waiting in the mempool (#20)"));
        assert!(!state.mempool.iter().any(|tx| tx.issue == 21));
    }

    #[test]
    fn waiting_transaction_is_announced_when_it_lands() {
        let mut state = ChainState::default();
        state.mempool.push(pending(5, "bob", FeeTier::Low, 50_000));
        let notices = step(&mut state, vec![submit(6, "carol", "low")]);
        let bob = notices.iter().find(|n| n.issue == 5).expect("bob notified");
        assert_eq!(bob.message, "Landed in block 1 after waiting in the mempool.");
    }

    #[test]
    fn rerun_with_same_issue_does_not_duplicate() {
        let mut state = ChainState::default();
        state.mempool.push(pending(5, "bob", FeeTier::Low, BLOCK_CAPACITY_CU + 1));
        step(&mut state, vec![submit(5, "bob", "low")]);
        assert_eq!(state.mempool.iter().filter(|tx| tx.issue == 5).count(), 1);
    }

    #[test]
    fn no_submissions_and_empty_mempool_changes_nothing() {
        let mut state = ChainState::default();
        assert!(step(&mut state, Vec::new()).is_empty());
        assert_eq!(state, ChainState::default());
    }

    #[test]
    fn outbid_transaction_waits_and_is_told_so() {
        let mut state = ChainState::default();
        state.mempool.push(pending(1, "whale1", FeeTier::Max, BLOCK_CAPACITY_CU / 2));
        state.mempool.push(pending(2, "whale2", FeeTier::Max, BLOCK_CAPACITY_CU / 2));
        let notices = step(&mut state, vec![submit(99, "minnow", "low")]);
        assert_eq!(state.latest_block.used_compute_units(), BLOCK_CAPACITY_CU);
        assert_eq!(state.mempool.iter().map(|tx| tx.issue).collect::<Vec<_>>(), vec![99]);
        let minnow = notices.iter().find(|n| n.issue == 99).expect("minnow notified");
        assert!(minnow.message.starts_with("Waiting in the mempool. Higher-fee transactions filled block 1"));
    }
}
