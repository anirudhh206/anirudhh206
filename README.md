<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/banner-narrow.svg">
  <img src="assets/dossier/banner.svg" alt="Anirudh Vashisth. Engineering, research, systems. Computational systems, security engineering, quantitative methods, artificial intelligence. A dark server corridor in perspective, lit by a crimson doorway at its far end." width="100%">
</picture>

<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/domains-narrow.svg">
  <img src="assets/dossier/domains.svg" alt="Research domains. A, quantitative engineering: statistical modelling and validation of market signals and forecasting systems. B, security engineering: detection, attestation and verification in networked and on-chain systems. C, artificial intelligence: multi-agent systems with explicit limits on what an agent may do. D, systems engineering: programs written close to the runtime, where compute cost is a design constraint." width="100%">
</picture>

<a href="https://auron-mocha.vercel.app">
<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/project-auron-narrow.svg">
  <img src="assets/dossier/project-auron.svg" alt="Auron. Blockchain / financial infrastructure. Status: devnet. Programmable stablecoin settlement infrastructure on Solana, connecting on-chain assets to local payment rails. Stack: Solana, TypeScript, Next.js, Anchor, Supabase. Payment path from stablecoin, through settlement on Solana and payment orchestration, to local rails. A failed payout is refunded on-chain. Devnet run, June 2026: 29 payments through the full pipeline, 5 s average from verification to payout, 12 induced failures, all recovered or refunded. The rupee payout step is simulated until the payout partner approves business verification." width="100%">
</picture>
</a>

<a href="https://github.com/anirudhh206/Ashlar">
<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/project-ashlar-narrow.svg">
  <img src="assets/dossier/project-ashlar.svg" alt="Ashlar. AI agents / financial workflows. Status: devnet. Compiles a plain-English rule into a fixed on-chain program with spend caps. The AI agent advises and cannot sign; a standalone verifier re-checks every step against the ledger. Stack: TypeScript, Rust, Anchor, Solana. A plain-English rule is compiled into a fixed program. Five on-chain gates run in order, Fetch, Compliance, Approval, Guardrail and Settle, then a standalone verifier checks the attestations. The AI agent advises and cannot sign. Runs on Solana devnet: all five gates complete and the verifier passes every attested step." width="100%">
</picture>
</a>

<a href="https://github.com/anirudhh206/Xypher">
<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/project-xypher-narrow.svg">
  <img src="assets/dossier/project-xypher.svg" alt="Xypher. Confidential computation / DeFi credit. Status: testnet. Credit scoring for DeFi lending, computed inside secure hardware and published on-chain as attestations. Stack: TypeScript, Solidity, Chainlink. Position and bank data enter a hardware enclave; only an attested credit tier leaves it. Maximum loan to value by tier: Sovereign 90%, Assured 80%, Verified 70%, Building 60%, Restricted ineligible, against 66% on Aave v3. Built for the Chainlink Convergence Hackathon 2026, on Ethereum Sepolia. Tier limits are the protocol's design parameters." width="100%">
</picture>
</a>

<a href="https://github.com/anirudhh206/Quant-Analysis-model">
<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/project-quant-narrow.svg">
  <img src="assets/dossier/project-quant.svg" alt="Quantitative research. Quantitative finance / computational research. Status: research. A Numerai Signals model. Validation leakage was found and closed by widening the embargo from 1 to 9 eras; a liquidity-weighted ensemble then scored higher real Alpha than the single model. Stack: Python, LightGBM, NumPy, pandas, SciPy. Real Alpha on the 150 most recent validation eras: single model 0.003187, plain bagging 0.003207, liquidity-weighted ensemble 0.004152, which is 30.3 percent above the single model. Alpha is computed locally with Numerai's published scoring code on validation eras, at zero stake. These are not live payouts." width="100%">
</picture>
</a>

<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/project-netblock-narrow.svg">
  <img src="assets/dossier/project-netblock.svg" alt="NetBlock. Security engineering / network intelligence. Status: ongoing, university project. A network-device behavioral anomaly detection system designed to identify abnormal patterns in network infrastructure through traffic analysis, telemetry, statistical methods and machine learning. Stack: Python, Docker, Machine learning, Network telemetry. An illustrative network topology with one device flagged for anomalous behavior. It is a schematic, not measured data. In development. The architecture is a design; no detection results are claimed." width="100%">
</picture>

<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/archive-narrow.svg">
  <img src="assets/dossier/archive.svg" alt="Additional repositories. Cortex: Lending on Hedera where collateral requirements follow a wallet's score instead of treating every address the same. Stack: Solidity / TypeScript. Cognify: Supply-chain finance run by multiple agents, with MeTTa symbolic reasoning and escrow contracts. Built for the ASI Alliance Hackathon. Stack: Python / MeTTa. Traction Control: Multi-agent growth engine for outreach and lead generation across Discord, Telegram, Twitter, Reddit, email and Hacker News. Stack: Python. ClimateOS: Flood early-warning model trained on India flood data from 2015 to 2024, predicting 24 to 48 hours ahead. Stack: Python / gradient boosting. Solana Native Dev: Solana programs written without a framework, using Pinocchio, to keep compute costs low. Stack: Rust / Pinocchio." width="100%">
</picture>

<sub>Repositories: [Cortex](https://github.com/anirudhh206/Cortex), [Cognify](https://github.com/anirudhh206/cognify), [Traction Control](https://github.com/anirudhh206/Traction_control), [ClimateOS](https://github.com/anirudhh206/SentinelOS), [Solana Native Dev](https://github.com/anirudhh206/Solana-Native-development).</sub>

<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/experiments-narrow.svg">
  <img src="assets/dossier/experiments.svg" alt="Experiment log. Experiment 001. Topic: Validation leakage in a Numerai Signals model. Objective: Check whether overlapping eras leaked labels into the validation folds.. Approach: A 60-day target on weekly eras overlaps about 8.6 eras, so the 1-era embargo was widened to 9. Real Alpha was then compared across a single model, plain bagging and a liquidity-weighted ensemble.. Result: The ensemble scored 0.004152 against 0.003187 for the single model, 30.3% higher, on the 150 most recent validation eras. Local scoring, zero stake.. Repository: github.com/anirudhh206/Quant-Analysis-model. Experiment 002. Topic: Failure handling in an on-chain payment pipeline. Objective: Confirm that a failed payout returns the USDC to the wallet.. Approach: 29 devnet payments through quote, sign, verify, payout and receipt, with 12 failures induced.. Result: All 12 induced failures were recovered or refunded. Verification to payout averaged 5 s. The rupee payout was simulated.. Repository: Not public." width="100%">
</picture>

<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/environment-narrow.svg">
  <img src="assets/dossier/environment.svg" alt="Engineering environment, as used in public repositories. Programming: Rust, TypeScript, JavaScript, Python, C++, Solidity. Blockchain: Solana, Anchor, Pinocchio, Hardhat, Chainlink. Systems: Docker, Kubernetes, Git. Research: NumPy, pandas, SciPy, scikit-learn, LightGBM, MeTTa. Application: Next.js, Node.js." width="100%">
</picture>

<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/open-source-narrow.svg">
  <img src="assets/dossier/open-source.svg" alt="Open source. Pull requests opened in other projects, updated daily." width="100%">
</picture>

<!-- upstream:start -->
| Project | Change | Status |
|---|---|---|
| [anza-xyz/agave](https://github.com/anza-xyz/agave) | [#15056](https://github.com/anza-xyz/agave/pull/15056): banking_stage: recreate cost pacer on bank change, not just slot change | Merged Sep 2026 |
| [anza-xyz/agave](https://github.com/anza-xyz/agave) | [#15055](https://github.com/anza-xyz/agave/pull/15055): votor-transport: size connection/ban buffers for epoch-churn overlap | In review |
<!-- upstream:end -->

<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/activity-narrow.svg">
  <img src="assets/dossier/activity.svg" alt="Contribution activity from 21 Dec 2025 to 21 Dec 2026: 854 contributions, the most in August 2026 with 185. Code by language in public repositories: TypeScript 46%, Python 21%, JavaScript 20%, Solidity 11%, Rust 2%." width="100%">
</picture>

<picture>
  <source media="(max-width: 640px)" srcset="assets/dossier/footer-narrow.svg">
  <img src="assets/dossier/footer.svg" alt="Engineering, research, open source." width="100%">
</picture>

[GitHub](https://github.com/anirudhh206)&emsp;[LinkedIn](https://www.linkedin.com/in/anirudh-vashisth/)&emsp;[X](https://x.com/nerd_jackedd)
