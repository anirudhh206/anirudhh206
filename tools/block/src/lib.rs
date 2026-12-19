//! The playable block on the profile README.
//!
//! Visitors open an issue titled `tx|<fee>`. Each workflow run admits the new
//! transactions into the mempool, packs one block by compute unit price, and
//! redraws `assets/block.svg`.

pub mod chain;
pub mod model;
pub mod render;
pub mod scheduler;
