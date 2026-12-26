# Prioritised implementation roadmap

Status: **awaiting approval** (2026-12-04). Nothing here has been implemented. Effort: S < 2 h, M ½–2 days, L > 2 days. Issue IDs refer to [UX_UI_AUDIT.md](UX_UI_AUDIT.md); decisions to [DESIGN_DECISION_LOG.md](DESIGN_DECISION_LOG.md).

## Phase 1 — Critical accessibility and usability fixes
Small, low-risk, independent changes.

| Item | Issues | Decision | Effort | Files |
|---|---|---|---|---|
| Stop auto-opening the welcome dialog (or, at minimum, return focus on close) | UX-01, A11Y-02 | DDR-102 | S | `static/js/quickpeek.js`, `main/index.html` |
| Fix 320 px reflow in the header | A11Y-01 | DDR-107 (interim: allow nav to wrap) | S | `static/css/sections.css` |
| Make hero motion finite | A11Y-03 | DDR-104 | S | `static/css/motion.css` |
| Input border contrast token | A11Y-06 | DDR-110 | S | `tokens.css`, `components.css` |
| Remove the decorative teaser chart from paper pages | CONT-02 | DDR-106 | S | `projects/academic.html` |
| Stop calling coursework "publications" (label change) | CONT-01 | DDR-106 | S | `sections/home_research_band.html` |

## Phase 2 — Navigation and information architecture

| Item | Issues | Decision | Effort |
|---|---|---|---|
| Identity-first hero: name H1, role line, proof line, Resume + Contact buttons, visible at all widths | UX-02 | DDR-101 | M |
| "Resume" nav item; default resume + PDF; Quick Peek as secondary panel | UX-03 | DDR-103 | M |
| Mobile disclosure nav with persistent Contact | IA-05 | DDR-107 | M |
| Filters and newest-first sort on lists (interim), then the unified `/projects/` index with redirects | IA-02 | DDR-105 | M → L |
| Fold Activities into About/Experience; add About page with the "how it connects" narrative | IA-04 | — | M |
| Apply the glossary everywhere | IA-03 | — | S |

## Phase 3 — Design system and consistency

| Item | Issues | Effort |
|---|---|---|
| New tokens: `--text-display-sm`, `--measure-prose`, `--measure-doc`, `--radius-xs`, `--space-9`, `--color-input-border` | CONS-02 | S |
| One page-header macro with page/paper/case variants | CONS-01 | S |
| One metric component; retire `.stat` and `.phone__metric` | Matrix | M |
| Timeline component replacing "notifications"; "You" → initials | UX-04 | S |
| Date format and year semantics | UX-05 | S |
| Consolidate breakpoints to 520/760/1100 | CONS-02 | S |

## Phase 4 — Content and professional positioning
*Requires the site owner; the reviewer must not invent achievements.*

| Item | Issues | Effort |
|---|---|---|
| Collect and link artefacts (capstone PDF, repos, slides, redacted reports) | CONT-01 | M–L |
| Add "My part" to every case study | CONT-04 | M |
| Outcome for every featured project; demote ones without | CONT-03 | M |
| Outcome-based home stats; resolve `TODO` values | CONT-05 | S |
| Research interests and collaboration statement | Journeys 3, 6 | S |
| Confirm target roles (`status` TODO) and surface them in the hero | Journey 1 | S |

## Phase 5 — Performance and responsive optimisation

| Item | Issues | Effort |
|---|---|---|
| SVG icon sprite; drop the Tabler webfont | PERF-01 | M |
| Self-host and preload fonts | PERF-01 | S |
| Lighthouse (mobile, throttled) baseline before/after; record in this doc | PERF-01 | S |
| Home length budget (≤ ~5,000 px at 1280 px): cap research band, merge Services/Stats into the hero proof | IA-01 | M |
| Cross-browser pass (Safari, Firefox, Edge) and VoiceOver/NVDA pass | Not verified items | M |

## Phase 6 — Visual refinement and differentiation

| Item | Effort |
|---|---|
| Rework the hero collage to show *real* artefacts (a real figure from the capstone, a real code excerpt, a real metric) at ≥ 1100 px | M |
| Inverse research band only in light theme | S |
| Open Graph image, canonical URL, `Person` JSON-LD | S |
| Per-project real figures following the data-viz standard | L (content-dependent) |

## Suggested sequencing

Phase 1 can ship as one small PR. Phases 2 and 3 overlap (the hero and nav work will create the header macro and tokens). Phase 4 runs in parallel and is owner-driven. Re-score with the [validation checklist](VALIDATION_CHECKLIST.md) after Phases 1–2.
