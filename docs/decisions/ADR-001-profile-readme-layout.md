# ADR-001: Profile README layout

Status: accepted, 2026-12-20. Visual language and layout superseded by ADR-002 (2026-12-21); the
rendering research below still applies.

## Context

The profile README is the first thing a visitor sees on the profile page. The evidence below is what
shaped the layout. Evidence levels: E2 observed in real repositories, E3 official documentation or
primary source, E4 measured or executed here.

- **Attention is short (E3).** GitHub's own guide for job seekers says hiring managers look at
  projects for "a couple minutes" and recommends 3 to 5 pinned projects, a concise bio, and a
  README with an introduction and a few best projects with commentary.
- **The elite pattern is small (E2).** Of 25 well-known developers' profile READMEs fetched, the
  median is 1.2 KB and 16 lines. Most have no stats card, typing banner or generated header. The
  distinctive ones pair one signature visual with a very short text (for example a single custom
  image linking to a site, or a one-sentence bio).
- **The column is narrow and variable (E4, measured on github.com).** README width is 846 px at a
  1440 px window, 576 px at 1024 px, and 294 px on a 375 px phone. On the phone the README begins
  658 px down the page, below the avatar, links and achievements, so a desktop-sized figure is
  scaled to about 35% and the first phone screen shows almost none of the README.
- **The renderer allows more layout than expected (E4, GitHub's markdown API with generic
  markup).** It keeps multiple `<source media>` queries including `(max-width: 600px)`, `<details>`,
  `align`, table cell widths and inline side-by-side images. It strips `style`, `class` and inline
  `<svg>`. Tables draw borders, and a table never reflows to one column on a phone.
- **Widgets are fragile (E3 and blog consensus).** Each stats or banner widget is a separate
  third-party endpoint that can break silently; none of the 25 exemplars depended on more than one.

## Decision

A tiered, responsive page built only from images we generate and native text.

1. **Hero** carries identity and the one-line positioning inside the image, with a phone-width variant,
   because on a phone it is nearly the only thing above the fold.
2. **Timeline** is the index: when each project was built, grouped by domain colour.
3. **Domain sections** (On-chain, Quant and ML, Agents) hold each project as a native title, one line
   and stack. Four featured projects show their figure by default; two keep it behind a
   `<details>` disclosure; the rest are text only. Hierarchy shows which work to look at first.
4. **Every plate has a phone-width variant** served with
   `<source media="(max-width: 640px)">`, designed for a 320 px canvas so labels stay legible at 294 px.
5. No third-party widgets. The upstream pull-request table stays automated.

## Alternatives rejected

- **Text only plus a hero.** Matches the elite pattern and is the cheapest, but loses the breadth
  and the proof the owner explicitly asked to show.
- **All figures visible, desktop only (the previous layout).** Strong on desktop, but illegible on a
  phone and long to scan; the two-tier version keeps the visuals and shortens the page.
- **One composite "bento" image for the work section.** High impact, but tiles cannot link, text
  would be duplicated, and it needs the most build effort.
- **Tables or floats for two columns.** Tables draw borders and never stack on a phone; floated
  images stay at a fixed share of a 294 px column.
- **Stats cards, typing banners, snake and badge rows.** Rejected on taste and on fragility.

## Consequences

- Twice the image files per plate; the generator in `tools/visuals/` builds both from one data source.
- Text inside images is a trade-off. Each image has descriptive alt text and the same facts appear
  in native text nearby.
- Account settings sit outside the README and are the owner's to change: the profile display name,
  the bio, which repositories are pinned, and the repository descriptions that appear on pinned cards.

## Revisit when

- GitHub changes how it sanitizes or sizes images, or stops honouring `<source media>`.
- The project count grows past about 12, when the timeline needs paging.
- Real traffic data shows most visitors open the collapsed figures; then show them by default.

## Amendment, 2026-12-20: dark only

The owner asked for the design to be dark. Every plate is now a single dark design with its own
panel in GitHub's dark canvas colour (`#0D1117`), so it looks dark on a white page and merges into
the page in GitHub's default dark theme.

- The light variants and the `prefers-color-scheme` sources are gone; each `<picture>` keeps only the
  phone source. This halves the asset count. The light set is recoverable from commit `e293c8a`.
- The text between plates is native and follows the visitor's GitHub theme. It cannot be forced dark.
- Verified on the live profile before this change: GitHub serves the wide plates at 1440 px and the
  `-narrow` plates at 375 px.
- Revisit if GitHub's dimmed or high-contrast themes make the panel edges look wrong, or if the
  owner wants light visitors to get a light design again.

## Amendment, 2026-12-21: first-person voice, a lit panel and one slow light

The owner asked for a README that describes them and their work, with smooth animation and a dark,
mysterious mood.

- **Voice.** Project text is first person ("I built ..."). A short opening says what the work has in
  common: systems that show their work. Each example in it comes from a repository fact: Auron
  refunds on a failed payout, Ashlar's agent cannot sign, and the Numerai validation was checked for
  a label leak. All eight repositories list a single contributor (GitHub API), so "I" is accurate.
- **Outline.** `##` for the four sections, `###` for each project, so GitHub's outline menu works.
  The stack sits under the project name, then the description, then the figure and its footnote.
- **Mood without decoration.** Each panel is lit from the centre and falls back to `#0D1117` at the
  rim, so in GitHub's dark theme a plate has no visible edge. One soft beam crosses every plate on a
  20 s loop that moves for 8 s and rests for 12 s, with a different phase per plate.
- **Motion budget.** Images animate from page load, so any draw-in on a plate below the fold has
  finished before it is seen. Only the hero gets an orchestrated intro: the mid price lights, the
  book draws outward from it, the name emerges from the middle outward. Every other plate relies on
  loops that fade at both ends, so they restart without a pop. `prefers-reduced-motion` stops all of
  it and leaves the finished frame.
- Revisit if the beam reads as a loading shimmer on real displays, or if GitHub starts lazy-loading
  README images, which would make below-the-fold intros worth adding.
