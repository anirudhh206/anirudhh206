# ADR-002: Dark engineering dossier

Status: accepted, 2026-12-21. Supersedes the visual language and layout of ADR-001 (its
research on GitHub's rendering limits still holds).

## Context

Three earlier designs were rejected by the owner: a quiet text README, a set of serif diagram
plates, and a dark "mystery" variant of those plates. The last round of feedback was that it looked
like a GitHub README, was too busy and too long, hard to read, set in the wrong fonts, and written
in a voice that was not theirs. The owner then supplied a written brief for a "dark engineering
dossier": a cinematic banner, formal technical writing, crimson on near-black, original animated
graphics, and a rule against any unverified claim.

## Decision

- **One system, 13 plates.** A banner, research domains, five project plates, additional
  repositories, an experiment log, the engineering environment, an open source header, the
  activity graph and a footer. Almost all text lives inside the plates, so the page reads as one
  designed document. Project plates link to their repositories; the alt text carries the content.
- **Voice.** Formal, impersonal, short. No first person, no promotional language.
- **Palette** is the brief's. `#686E7B` reaches only 3.9:1 on `#08090C`, so it is used for rules and
  decoration; small text uses `#A0A4AE` (8.0:1) and a lifted crimson `#EE4B5E` (5.5:1).
- **Type.** Space Grotesk Bold and Medium for titles, Inter for descriptions, JetBrains Mono for
  labels, all converted to outlines (GitHub's image sandbox blocks web fonts). Each is a static Latin
  subset of about 10 KB in `tools/fonts/`, with its OFL licence beside it. Space Grotesk and Inter
  came from `github.com/google/fonts` with the owner's approval; JetBrains Mono was already installed.
- **Animated SVG, not GIF.** A GIF is limited to 256 colours, bands badly on dark gradients and
  would be several MB. The SVG plates total about 0.5 MB per device, stay sharp at any density, and
  honour `prefers-reduced-motion`.
- **Motion budget.** One orchestrated sequence in the banner (the doorway ignites, the corridor
  draws toward the viewer, the name appears letter by letter), then only slow loops: a scan line,
  breathing light, dust, one packet per diagram, one ring on a live status. Images animate from page
  load, so intros on plates below the fold would finish unseen; those plates use loops only.
- **Verification rule.** Every project fact comes from its README, its repository or the owner's
  brief, and anything unverifiable says so on the plate (NetBlock: "No public repository" and "no
  detection results are claimed"). The stack list shows only technologies found in public
  repositories (language mix, `package.json`, `requirements.txt`, `compose.yaml`).
- **Live data.** The activity graph uses GitHub's own contribution calendar. The daily workflow runs
  `tools/fetch_activity.py` and rebuilds that one plate. A failed fetch keeps the previous data.
- **Tests.** `tools/test_dossier.py` checks that every README image has the generator's exact alt
  text, that every asset exists, that each SVG is valid with no external references, and a size
  budget. It skips itself when `fonttools` is absent.

## Alternatives rejected

- **Markdown-native sections with a few images.** This is what read as "a GitHub README".
- **GIF banner.** Larger, lower quality, not resolution independent.
- **One large SVG for the whole page.** Cannot link to different repositories, cannot reflow for
  phones, and is heavy to load.
- **The brief's full inventory** (AWS, PostgreSQL, Supabase, Linux, current investigations, 3D
  contribution skyline). Left out until they can be evidenced; see Consequences.

## Consequences

- Text in images is not selectable or searchable. Alt text carries it, and the repository links
  also appear as native text below the additional repositories plate.
- The plates are separate images, so GitHub's page background shows in the gaps: a thin line in the
  dark theme, a thin white line in the light theme.
- The native upstream table is the only element that does not fit a 294 px phone column; it scrolls
  sideways. Its markup belongs to `tools/update_upstream.py`.
- Adding or changing a plate means editing its module and regenerating the README image block.
  The alt-text test fails loudly if the two drift apart.
- Rust is 2% of public code bytes. That is the measured value and is shown as is.

## Revisit when

- GitHub changes how it sanitises SVG or `<picture>`, or starts lazy-loading README images, which
  would make intros below the fold worth adding.
- The owner can evidence more technologies or current investigations; add them to the data in
  `tools/dossier/sections.py`.
- The activity workflow fails in practice (its first scheduled run has not happened yet).
- The old generator (`tools/visuals/`, `tools/build_visuals.py`) and its assets are deleted, which
  needs the owner's approval.
