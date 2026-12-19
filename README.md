<a href="https://github.com/anza-xyz/agave/pull/15056"><img src="./assets/hero.svg" width="100%" alt="ANIRUDH, spelled out of transactions in a packed Solana block. I write Rust inside Solana's validator. My fix to agave's transaction scheduler is merged."></a>

Find me on [LinkedIn](https://www.linkedin.com/in/anirudh-vashisth/) or [X](https://x.com/nerd_jackedd).

### Get your transaction into my next block

Pick a fee. It opens an issue; submit it and a scheduler I wrote in Rust packs your transaction by compute unit price, the same ordering Solana validators use. Higher fees go first, and if the block fills up you wait in the mempool. Your name shows up on the block below, and the bot replies with where you landed.

<a href="https://github.com/anirudhh206/anirudhh206/issues/new?title=tx%7Clow&body=Submit%20this%20issue%20to%20send%20a%20low-fee%20transaction%20into%20my%20next%20block.%20You%20don%27t%20need%20to%20change%20anything%3B%20a%20bot%20will%20reply%20with%20where%20it%20landed."><img src="./assets/fee-low.svg" width="24%" alt="Send a low-fee transaction"></a>
<a href="https://github.com/anirudhh206/anirudhh206/issues/new?title=tx%7Cmedium&body=Submit%20this%20issue%20to%20send%20a%20medium-fee%20transaction%20into%20my%20next%20block.%20You%20don%27t%20need%20to%20change%20anything%3B%20a%20bot%20will%20reply%20with%20where%20it%20landed."><img src="./assets/fee-medium.svg" width="24%" alt="Send a medium-fee transaction"></a>
<a href="https://github.com/anirudhh206/anirudhh206/issues/new?title=tx%7Chigh&body=Submit%20this%20issue%20to%20send%20a%20high-fee%20transaction%20into%20my%20next%20block.%20You%20don%27t%20need%20to%20change%20anything%3B%20a%20bot%20will%20reply%20with%20where%20it%20landed."><img src="./assets/fee-high.svg" width="24%" alt="Send a high-fee transaction"></a>
<a href="https://github.com/anirudhh206/anirudhh206/issues/new?title=tx%7Cmax&body=Submit%20this%20issue%20to%20send%20a%20max-fee%20transaction%20into%20my%20next%20block.%20You%20don%27t%20need%20to%20change%20anything%3B%20a%20bot%20will%20reply%20with%20where%20it%20landed."><img src="./assets/fee-max.svg" width="24%" alt="Send a max-fee transaction"></a>

<img src="./assets/block.svg" width="100%" alt="The latest block, filled with visitors' transactions ordered by fee.">

<a href="https://github.com/anza-xyz/agave/pull/15056"><img src="./assets/fix.svg" width="100%" alt="A bank can change while the slot stays the same. During a sad leader handover, agave's scheduler kept pacing against a discarded bank. I keyed the transition on bank_id instead. Merged in anza-xyz/agave #15056."></a>

### Upstream work

Pull requests I've opened in other projects. This list updates itself every day.

<!-- upstream:start -->
| Project | Change | Status |
|---|---|---|
| [anza-xyz/agave](https://github.com/anza-xyz/agave) | [#15056](https://github.com/anza-xyz/agave/pull/15056): banking_stage: recreate cost pacer on bank change, not just slot change | Merged Sep 2026 |
| [anza-xyz/agave](https://github.com/anza-xyz/agave) | [#15055](https://github.com/anza-xyz/agave/pull/15055): votor-transport: size connection/ban buffers for epoch-churn overlap | In review |
<!-- upstream:end -->

### Projects

<a href="https://github.com/anirudhh206/Ashlar"><img src="./assets/projects/ashlar.svg" width="100%" alt="Ashlar: turns a plain-English payment rule into a fixed on-chain program with spend caps and a verifiable proof trail."></a>
<a href="https://github.com/anirudhh206/Quant-Analysis-model"><img src="./assets/projects/quant.svg" width="100%" alt="Numerai Signals model: a live market model; I found a label leak in my validation and widened the embargo from 1 to 9 eras."></a>
<a href="https://github.com/anirudhh206/Solana-Native-development"><img src="./assets/projects/pinocchio.svg" width="100%" alt="Solana Native Dev: Solana programs written without a framework, using Pinocchio."></a>
<a href="https://github.com/anirudhh206/Xypher"><img src="./assets/projects/xypher.svg" width="100%" alt="Xypher: private credit scores for DeFi lending, computed inside secure hardware."></a>

### Activity

<img src="./profile/stats.svg" width="49%" alt="GitHub stats"> <img src="./profile/top-langs.svg" width="49%" alt="Top languages">
