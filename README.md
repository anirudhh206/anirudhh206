<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/hero-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/hero-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" alt="Anirudh Vashisth. I write Rust and TypeScript for Solana, and Python for quantitative and ML work. An order book depth chart frames the name: bids in teal on the left, asks in rust on the right, rising away from the mid price." width="100%">
</picture>

[LinkedIn](https://www.linkedin.com/in/anirudh-vashisth/) · [X](https://x.com/nerd_jackedd)

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/timeline-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/timeline-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/timeline-dark.svg">
  <img src="assets/timeline-light.svg" alt="Timeline from October 2025 to October 2026. On-chain: Xypher, Cortex, Auron, Solana Native Dev, Ashlar and a merged agave pull request. Quant and ML: ClimateOS and the Numerai model. Agents: Cognify and Traction Control." width="100%">
</picture>

<sub>Bars run from a repository's creation to its last push. Auron has no public repository and the agave pull request is dated only by month, so both are marks placed mid-month.</sub>

## On-chain

**[Auron](https://auron-mocha.vercel.app)**<br>
Pay any UPI ID or QR code with USDC from a Phantom wallet. Runs end to end on Solana devnet; the final rupee payout is simulated until the payout partner approves business verification.<br>
<sub>TypeScript, Solana</sub>

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/auron-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/auron-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/auron-dark.svg">
  <img src="assets/auron-light.svg" alt="Auron payment pipeline: Quote, Sign, Verify, Pay out, Receipt. If the payout fails, the USDC returns to the wallet on-chain." width="100%">
</picture>

<sub>Devnet run, June 2026, rupee payout simulated: 29 payments through the full pipeline, 5 s average from verification to payout, 12 induced failures, all recovered or refunded.</sub>

**[Ashlar](https://github.com/anirudhh206/Ashlar)**<br>
Compiles a plain-English rule such as "pay every approved invoice every Friday" into a fixed on-chain program with spend caps. The AI agent advises and cannot sign, and a standalone verifier re-checks every step against the ledger.<br>
<sub>TypeScript, Rust</sub>

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/ashlar-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/ashlar-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/ashlar-dark.svg">
  <img src="assets/ashlar-light.svg" alt="Ashlar: a plain-English rule is compiled into a fixed program. Five on-chain gates, Fetch, Compliance, Approval, Guardrail and Settle, run in order and each writes an attestation. The AI agent advises but cannot sign. A standalone verifier re-checks the attestation chain." width="100%">
</picture>

<sub>Runs on Solana devnet: all five gates complete and the verifier passes every attested step.</sub>

**[Xypher](https://github.com/anirudhh206/Xypher)**<br>
Credit scores for DeFi lending, computed inside secure hardware and published on-chain as attestations.<br>
<sub>TypeScript, Solidity, Chainlink</sub>

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/xypher-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/xypher-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/xypher-dark.svg">
  <img src="assets/xypher-light.svg" alt="Xypher: financial data from Aave, Morpho, Compound and a bank enters a hardware enclave; only a credit tier leaves it. Maximum loan to value by tier: Sovereign 90%, Assured 80%, Verified 70%, Building 60%, Restricted ineligible, against 66% on Aave v3." width="100%">
</picture>

<sub>Built for the Chainlink Convergence Hackathon 2026, on Ethereum Sepolia. Tier limits are the protocol's design parameters.</sub>

**[Cortex](https://github.com/anirudhh206/Cortex)**<br>
Lending on Hedera where collateral requirements follow a wallet's score instead of treating every address the same.<br>
<sub>Solidity, TypeScript</sub>

<details>
<summary>How it works</summary>
<br>

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/cortex-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/cortex-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/cortex-dark.svg">
  <img src="assets/cortex-light.svg" alt="Cortex: as a wallet's reputation score rises from the 0 to 20 band to the 81 to 100 band, required margin falls from 20% to 5% and maximum credit rises from $0 to $50,000." width="100%">
</picture>

<sub>Hedera testnet. Score bands and limits are protocol design parameters from the spec.</sub>

</details>

**[Solana Native Dev](https://github.com/anirudhh206/Solana-Native-development)**<br>
Solana programs written without a framework, using Pinocchio, to keep compute costs low.<br>
<sub>Rust, Pinocchio</sub>

## Quant and ML

**[Numerai Signals model](https://github.com/anirudhh206/Quant-Analysis-model)**<br>
A model submitted to Numerai Signals at zero stake. I found a label leak in my own validation and closed it by widening the embargo from 1 to 9 eras. Weighting training by liquidity, which is what Alpha scores, lifted real Alpha 30% over the single model on the 150 most recent validation eras.<br>
<sub>Python, LightGBM, SEC EDGAR</sub>

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/numerai-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/numerai-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/numerai-dark.svg">
  <img src="assets/numerai-light.svg" alt="Numerai Signals model. Left: real Alpha on the 150 most recent validation eras for a single model, plain bagging and a liquidity-weighted ensemble (0.003187, 0.003207, 0.004152). Right: widening the cross-validation embargo from 1 era to 9 removed label overlap." width="100%">
</picture>

<sub>Alpha is computed locally with Numerai's published scoring code on validation eras. These are not live payouts.</sub>

**[ClimateOS](https://github.com/anirudhh206/SentinelOS)**<br>
A flood early-warning model trained on India flood data from 2015 to 2024, predicting 24 to 48 hours ahead.<br>
<sub>Python, gradient boosting</sub>

## Agents

**[Cognify](https://github.com/anirudhh206/cognify)**<br>
Supply-chain finance run by multiple agents, with MeTTa symbolic reasoning and escrow contracts. Built for the ASI Alliance Hackathon.<br>
<sub>Python, MeTTa</sub>

<details>
<summary>How it works</summary>
<br>

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/cognify-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/cognify-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/cognify-dark.svg">
  <img src="assets/cognify-light.svg" alt="Cognify reasoning trace for 'Is a 50 hour delay acceptable?': rule DEL_001 sets a 48 hour maximum, 50 hours is a violation, rule EXCEP_001 excuses it for weather, and the decision is to hold for manual review at 75% confidence." width="100%">
</picture>

<sub>A worked example from the project's README.</sub>

</details>

**[Traction Control](https://github.com/anirudhh206/Traction_control)**<br>
A multi-agent growth engine for outreach and lead generation across Discord, Telegram, Twitter, Reddit, email and Hacker News.<br>
<sub>Python</sub>

## Open source

Pull requests I've opened in other projects. This list updates itself every day.

<!-- upstream:start -->
| Project | Change | Status |
|---|---|---|
| [anza-xyz/agave](https://github.com/anza-xyz/agave) | [#15056](https://github.com/anza-xyz/agave/pull/15056): banking_stage: recreate cost pacer on bank change, not just slot change | Merged Sep 2026 |
| [anza-xyz/agave](https://github.com/anza-xyz/agave) | [#15055](https://github.com/anza-xyz/agave/pull/15055): votor-transport: size connection/ban buffers for epoch-churn overlap | In review |
<!-- upstream:end -->
