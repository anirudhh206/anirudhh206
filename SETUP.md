# Setup (about 10 minutes)

This file lives in the repo but is not shown on your profile. Only `README.md` is.

## 1. Put this folder at the ROOT of `anirudhh206/anirudhh206`

The repo must be **public** and named exactly like your username. GitHub only renders the `README.md` at the repo root and only runs workflows from the root `.github/workflows/`. Nothing inside a subfolder is used, which is why the old design never appeared.

Replace the repo's contents with this folder's contents (README.md, SETUP.md, `.github/`, `assets/`, `profile/`, `tools/` all at the top level), and delete the old nested `anirudhh206/` subfolder.

## 2. Count private contributions

GitHub → Settings → Public profile → Contributions & activity → tick **Include private contributions on my profile**. Without it the stats show less than you really did.

## 3. Create the `GH_PAT` secret

1. GitHub → Settings → Developer settings → Personal access tokens → **Tokens (classic)** → Generate new token.
2. Scopes: `repo` and `read:user`. Expiry: the longest you are comfortable with (put the renewal date in your calendar).
3. In the profile repo: Settings → Secrets and variables → Actions → **New repository secret** → name `GH_PAT`, paste the token.

Never paste the token into chat or commit it to a file.

The workflows fall back to the built-in `GITHUB_TOKEN` if `GH_PAT` is missing. They still run, but they only see public stats, and the keep-alive commit may not reset GitHub's 60-day inactivity timer.

## 4. Run each workflow once

Actions tab → pick each workflow → **Run workflow**:

1. **Update profile cards** (stats and top languages)
2. **Update upstream work** (the pull request table)

Until the cards workflow runs, the README shows dark "Initialising" placeholders in those slots. After the first run both refresh daily.

## Upstream work table

`tools/update_upstream.py` finds the pull requests you opened in other people's repositories and rewrites the table between the `<!-- upstream:start -->` and `<!-- upstream:end -->` markers in README.md. Don't edit inside the markers by hand; the next run overwrites it.

- It shows merged pull requests first (newest merge first), then open ones. Pull requests closed without merging are left out.
- Repos with fewer than 50 stars are left out, which hides tutorial and challenge repos. Change `MIN_STARS` to adjust, or add `"owner/name"` to `IGNORED_REPOS` to hide a specific repo.
- At most 8 rows (`MAX_ROWS`).
- If the GitHub API fails, the script exits with an error and leaves README.md untouched.

Run it locally with `python3 tools/update_upstream.py`, and its tests with `python3 -m unittest discover tools`.

## 5. Keep it alive

GitHub disables scheduled workflows after 60 days without repository activity. The **Keep alive** workflow makes one small commit a month using `GH_PAT`. Still glance at the Actions tab every month or two and re-enable anything marked disabled.

## The playable block

Visitors click a fee button in the README. It opens a new issue titled `tx|low`, `tx|medium`, `tx|high` or `tx|max`. When they submit it, the **Pack the block** workflow:

1. builds the Rust scheduler in `tools/block/`,
2. collects every open issue whose title starts with `tx|`,
3. admits them into the mempool (one pending transaction per person; any other title is rejected),
4. packs one block of 600,000 compute units, highest compute unit price first, ties to whoever came first,
5. commits `state/chain.json` and the redrawn `assets/block.svg`,
6. comments on each issue with where it landed, and closes it. Anyone left waiting gets another comment when their transaction lands in a later block.

Nothing to set up: it starts the first time someone opens a `tx|` issue. To try it yourself, click a fee button on your profile and submit the issue.

- `state/chain.json` is the chain. Don't edit it by hand while the workflow could be running. To reset the game, replace it with the genesis state (height 0, empty lists) and run `cargo run --release --manifest-path tools/block/Cargo.toml -- render state/chain.json assets/block.svg`.
- Anyone on GitHub can open issues, so anyone can trigger a run. Actions minutes are free on public repositories. To pause the game, disable the **Pack the block** workflow in the Actions tab.
- Tests: `cargo test --manifest-path tools/block/Cargo.toml`.

## Editing the design

Everything hand-designed comes from `tools/generate_assets.py`. Change text, colours, project descriptions or chips in the CONFIG block at the top, then run:

```
python3 tools/generate_assets.py
```

and commit the updated `assets/`. The block image is drawn by the Rust scheduler, not this script; its colours live in `tools/block/src/render.rs`. The hero is seeded with `random.Random(15056)` so the layout is stable between runs. It needs only Python 3, no packages. It never overwrites real stats cards that the workflows have already generated.

## Notes

- SVG text uses system fonts (Segoe UI, Helvetica Neue or Arial). The name in the hero is drawn from bars, so it looks the same everywhere. GitHub blocks external fonts inside README images.
- The only animation is in the hero: on load, the transactions that spell the name ignite left to right, once. Background bars are coloured by a made-up priority fee (ember to flame). It honours "reduce motion".
