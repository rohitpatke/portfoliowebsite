# Proposed design system

Status: **proposed** (2026-12-04). Builds on the existing `app/static/css/tokens.css` rather than replacing it; most values below already exist. New or changed tokens are marked **new** / **change**.

## Philosophy and brand personality

**"Lab notebook meets field report."** Precise, calm, evidence-led, with a little warmth. It should feel like the work of someone who measures things and writes them up clearly: intelligence and precision from type and structure, approachability from plain language and the serif display face, operational discipline from consistent metrics and dates.

Why this suits a researcher-engineer-operator: researchers trust restraint and citation; engineers trust structure and specifics; operations leaders trust numbers with units. All three distrust decoration that stands in for substance.

## Colour tokens

Keep the two-track semantic system; it encodes a real distinction and passes contrast.

| Token | Light | Dark | Use |
|---|---|---|---|
| `--color-bg` | #ffffff | #0c0c0e | Page |
| `--color-surface` / `-2` | #fafafa / #f4f4f5 | #141417 / #1c1c20 | Cards, hover |
| `--color-ink` | #18181b | #f4f4f5 | Headings, body emphasis |
| `--color-ink-muted` | #52525b | #a1a1aa | Body copy |
| `--color-ink-subtle` | #67676f | #8e8e98 | Meta (≥ 4.5:1 on bg; verify on surface-2) |
| `--color-line` | #e4e4e7 | #27272a | Decorative dividers only |
| `--color-input-border` **new** | #71717a | #71717a | Form fields, toggles (≥ 3:1) |
| `--color-academic` | #6d28d9 | #a78bfa | Research track |
| `--color-professional` | #0f766e | #2dd4bf | Professional track |
| `--color-focus` | ink | ink | Focus ring |
| `--color-danger` | #b91c1c | #fca5a5 | Errors |

Rules: track colour only for track identity, never for site-level UI (Quick Peek, initials → neutral). Colour never carries meaning alone. Inverse band only in light theme (**change**); in dark use `--color-surface`.

## Typography tokens

| Token | Value | Use |
|---|---|---|
| `--font-serif` | Instrument Serif | Display titles only (H1, section titles) |
| `--font-sans` | Inter 400/500/600 | Everything else |
| `--font-mono` | system mono | Code, data identifiers |
| `--text-xs`…`--text-lg` | 12 / 14 / 16 / 18 / 22 px | Unchanged |
| `--text-xl`, `--text-2xl` | clamp, unchanged | Section titles |
| `--text-display` | clamp(41.6 → 76 px) | Page H1 |
| `--text-display-sm` **new** | clamp(2.25rem, 1.5rem + 3vw, 3.75rem) | Detail-page H1 (replaces 3 ad-hoc clamps) |
| `--measure-prose` **new** | 42rem | Body text |
| `--measure-doc` **new** | 56rem | Resume, forms |
| Line height | 1.6 body · 1.15 headings · 1.02 display | Unchanged |

Rules: one serif size per page level; never set paragraphs in display serif (the home headline is the current exception to remove). Numbers in metrics use `font-variant-numeric: tabular-nums` (**new**). Units and approximations explicit ("~1,600 units").

## Spacing, layout, breakpoints

- Space scale `--space-1`…`--space-8` (4–64 px) unchanged; add `--space-9: 6rem` for section padding (**new**) instead of ad-hoc values.
- Containers: `--container` 80 rem, `--container-narrow` 46 rem; reading measure via `--measure-prose`.
- Breakpoints (documented constants; CSS media queries can't read custom properties): **sm 520 · md 760 · lg 1100**. Retire 420, 700 and 960 by folding them into these.
- Grid: 1 column < md; 2 columns for cards ≥ md; hero 3-column collage only ≥ lg.

## Shape and elevation

Radii `--radius-xs` 4 px (**new**, for code/inline), `--radius-sm` 8, `--radius-lg` 14, `--radius-pill`. No shadows. Elevation is expressed by surface tint and border only. The dialog is the one layer above the page (native backdrop).

## Iconography

Tabler outline, 1.5 px stroke. Icons accompany text; standalone icons only for universally recognised controls (close, external link, menu) and always with an accessible name. Ship as an inline SVG sprite of the icons actually used (≈ 20) instead of the full webfont (**change**, see PERF-01).

## Components and variants

| Component | Variants | States | Notes |
|---|---|---|---|
| Button | primary, secondary, small | hover, focus-visible, disabled, pressed (toggle) | Min 44 px tall on touch, 36 px compact on desktop |
| Pill (toggle) | neutral, track | `aria-pressed` | Filters, resume length |
| Link chip | artefact type (PDF, Code, Slides, Demo…) | hover, focus | Always includes project context for SR |
| Card | base, interactive | hover lift (motion-safe), focus overlay | All card-like things extend this |
| Project card | case, paper, coursework | — | Same slots in every variant: eyebrow (track · year), title, one-line meta, summary, 1–2 metrics or "Key finding", artefact chips |
| Metric | sm, md, lg | — | Replaces `.stat`, `.phone__metric`; value + unit + label + optional scope |
| Decision card | — | anchor link | Keep as is; it's a signature component |
| Page header | page, paper, case | — | One macro |
| Timeline item | role, education, activity | — | Replaces "notification" rows |
| Disclosure menu | mobile nav | expanded/collapsed | `aria-expanded`, Escape closes, focus returns |
| Dialog | — | — | Only on explicit user action; return focus |

## Interaction and motion

- Durations 160 / 320 / 700 ms; ease-out for entrances.
- **Allowed:** hover/press feedback, one-time entrance reveals, view transitions — all behind `prefers-reduced-motion: no-preference`.
- **Not allowed:** infinite loops or ambient drift longer than 5 s without a pause control (WCAG 2.2.2).
- Content is never hidden waiting for motion longer than the existing 3 s fallback.

## Accessibility requirements (component contract)

Every component ships with: visible focus; ≥ 24 × 24 px targets (44 px preferred on touch); text contrast ≥ 4.5:1 (3:1 for ≥ 24 px or 18.66 px bold); non-text contrast ≥ 3:1 for boundaries and states; accessible name matching visible label; works at 320 px and at 200 % text; no colour-only meaning.

## Data visualisation standards

- A chart appears only with project-specific data, labelled axes with units, a caption stating source and what to notice, and a text alternative (a table or a sentence with the key numbers).
- Track colours for series that map to tracks; otherwise neutral ink with one highlight colour.
- Prefer a metric tile to a chart when there are fewer than four numbers.
- Decorative "chart-like" graphics are not used on evidence pages.

## Content templates

### Technical case study (professional)
1. Title (outcome-oriented) · eyebrow "Case study · Org" · one-sentence summary
2. Facts: Role · **My part** (new) · Team · Timeline · Organisation
3. The problem (constraints included)
4. Decisions (2–4 decision cards)
5. Approach / architecture (diagram if a system was built)
6. Validation (how it was tested or measured)
7. Outcomes (metrics with units and scope)
8. What I'd do differently
9. Artefacts (links, or "Available on request: …")

### Research paper / thesis
1. Title · venue · authors (self highlighted) · dates
2. Abstract
3. Research questions
4. Method and data (dataset, sample, reproducibility link)
5. Key decisions
6. Results (real figure or metrics)
7. Limitations
8. Artefacts: PDF, code, data, slides; citation in a copyable format

### Coursework project
Short form: question · approach · finding · what it taught · artefact link. Shown in the index under Coursework, not on the home page by default.
