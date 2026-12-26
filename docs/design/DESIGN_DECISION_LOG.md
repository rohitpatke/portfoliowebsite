# Design Decision Log

The single place where design decisions and their reasons are recorded. Append new entries; don't delete old ones — change their status instead (Proposed → Approved → Implemented → Validated, or Rejected).

**Rationale source:** *Documented* = written in code comments or READMEs. *Inferred* = the reviewer's reading of intent.

## Existing decisions (reviewed 2026-12-04)

| ID | Category | Page / component | Existing design | Assessment | Rationale source | Supporting principle | Status |
|---|---|---|---|---|---|---|---|
| DDR-001 | Colour | Global tokens | Two-track semantic colour: violet = academic, teal = professional, grey = neutral; AA text colours in both themes | **Keep.** Encodes a real distinction; always paired with text labels | Documented (`tokens.css` header) | Consistency; 1.4.1 | Validated (axe 0 contrast violations in dark) |
| DDR-002 | Content structure | Case and paper detail | Problem → Decisions → Outcomes spine; decision cards with options, chosen, why | **Keep — signature.** Shows judgement and trade-offs | Documented (`cards.html`, README) | Show the judgement | Validated (rendered review) |
| DDR-003 | Typography | Detail pages | Paper pages: narrow column, serif title. Case pages: wide, sans title, facts box | **Keep with refinement.** Two modes signal two genres; share one header macro (CONS-01) | Inferred | Recognisable genres | Proposed refinement |
| DDR-004 | Visual style | Global | Flat: hairline borders, two radii, no shadows or gradients | **Keep.** Professional, durable, avoids startup clichés | Documented (`tokens.css`) | Calm, flat, legible | Validated |
| DDR-005 | Motion | Global | All motion behind `prefers-reduced-motion: no-preference`; reveal fallback after 3 s; print override | **Keep**, but finite loops only (DDR-104) | Documented (`motion.css`, `base.html`) | Accessible by default | Partially validated |
| DDR-006 | Progressive enhancement | Filters, Quick Peek | Filter pills hidden until JS runs; noscript message on Quick Peek | **Keep** | Documented | Works without JS | Validated (source) |
| DDR-007 | Feature | Quick Peek | JD-tailored resume generated client-side; nothing sent | **Keep as a secondary feature**; not as the only resume (DDR-103) | Documented | Memorability; privacy | Proposed change of placement |
| DDR-008 | Onboarding | Home | Welcome dialog auto-opens once per session; skipped on deep links | **Replaced** (DDR-102), then restored in revised form (DDR-112) | Documented (`quickpeek.js`) | — | Superseded by DDR-112 |
| DDR-009 | Hero | Home | Centred long headline in display serif surrounded by a decorative "workspace" collage | **Revise** (DDR-101) | Documented (template comment: headline first in DOM) | — | Proposed for revision |
| DDR-010 | IA | Global | Academic and professional work in separate lists and URL spaces | **Revise** (DDR-105); keep URLs | Documented (README: "separates research from professional work") | — | Proposed |
| DDR-011 | Metaphor | Cards, hero, experience | Workspace metaphor: comment bubbles ("You"), cursors, bell "notifications" | **Reduce** (DDR-108) | Inferred | — | Proposed |
| DDR-012 | Content pipeline | Content | Notion → Markdown → Jinja; malformed content stops startup; tests enforce skill aliases | **Keep.** Sustainable authoring with guardrails | Documented | Maintainability | Validated (209 tests pass) |

## Proposed decisions

### DDR-101 — Identity-first hero
| Field | |
|---|---|
| Date | 2026-12-04 |
| Category | Content hierarchy |
| Page/component | Home hero, nav |
| Existing design | H1 = 50-word sentence; name only in nav (hidden < 520 px); role in a small pill; collage around |
| Observed problem | Name/role not identifiable in 5 s; nothing actionable above the fold on mobile (UX-02) |
| Design objective | Visitor knows who, what, and what to do next in the first viewport at every width |
| Proposed decision | H1 = name. Below: role line (e.g. "Energy engineer and researcher — field operations, data tools, applied ML"), one proof line with 2–3 numbers, buttons **Resume** and **Contact**. Shorten the current headline to ≤ 25 words as the lead. Collage kept at ≥ 1100 px only, as supporting art |
| Rationale | Recognition; credibility; Fitts's law (primary actions near the focal point) |
| Alternatives considered | Keep sentence as H1 and add the name above it (keeps heading semantics weak); remove the collage entirely (loses memorability) |
| Trade-offs | Less "editorial" opening; collage hidden on smaller screens |
| Supporting principle | Principles 1, 2 |
| User impact | Recruiter 30-s task likely completes |
| Effort | S–M |
| Validation | 5-second test with 5 people; checklist V-01–V-03 |
| Status | Implemented 2026-12-04 (lead kept as the owner's sentence; collage kept ≥ 1100 px) |

### DDR-102 — Retire the auto-opening welcome dialog
| Field | |
|---|---|
| Existing design | Modal on first visit; joking title; Quick Peek form inside |
| Observed problem | Blocks first view; focus lost on close (A11Y-02); tone undercuts credibility for executive/academic audiences (UX-01) |
| Proposed decision | No auto-open. Quick Peek becomes a panel on the Resume page and a secondary hero link "Tailor my resume to your job description". Humour, if kept, moves to a low-stakes spot (404, footer) |
| Alternatives | Keep dialog but open on a button (acceptable fallback); keep auto-open but fix focus (fixes a11y, not the interruption) |
| Trade-offs | Fewer visitors discover Quick Peek immediately |
| Principle | Nielsen #3; principle 1 |
| Effort | S |
| Validation | V-04, V-05; track Quick Peek usage if analytics are added |
| Status | Implemented 2026-12-04; reversed in part by owner decision DDR-112 |

### DDR-103 — "Resume" as a first-class destination
| Field | |
|---|---|
| Existing design | Only a JD-tailored generator, labelled "Quick Peek" |
| Observed problem | No plain resume; low information scent (UX-03) |
| Proposed decision | Nav item **Resume** → `/resume/` showing a default resume (HTML + "Download PDF") immediately, with "Tailor to a job description" as a secondary panel. Static PDF also generated at build time |
| Alternatives | Link a static PDF only (loses the distinctive feature); keep name "Quick Peek" with a subtitle (still low scent) |
| Trade-offs | One more artefact to keep in sync with `site.yaml` |
| Principle | Jakob's law; recognition over recall |
| Effort | M |
| Validation | V-06; mobile journey 7 in ≤ 2 taps |
| Status | Implemented 2026-12-04 (default resume rendered client-side; no separate build-time PDF) |

### DDR-104 — Finite motion
| Field | |
|---|---|
| Existing design | Infinite drift (9 s) and wander (12 s) loops in hero |
| Observed problem | WCAG 2.2.2 for users without reduced-motion set (A11Y-03) |
| Proposed decision | Float-in once; drift at most one cycle; no infinite animations |
| Alternatives | Add a pause button (adds UI for decoration) |
| Effort | S |
| Validation | V-09 |
| Status | Implemented 2026-12-04 |

### DDR-105 — One Projects index with filters
| Field | |
|---|---|
| Existing design | `/academic/` (21) and `/professional/` (20), no filters |
| Observed problem | Forced provenance choice; long unfiltered lists; non-chronological order (IA-02) |
| Proposed decision | `/projects/` with Track (Professional · Research · Coursework) and Domain filters, URL-addressable, newest first; old list URLs redirect with the track preselected; detail URLs unchanged. Interim option: add the same filters to the two existing lists |
| Alternatives | Audience-based nav (rejected, see IA doc) |
| Trade-offs | Static export needs filter state in query strings handled client-side (works with the existing filter JS pattern) |
| Principle | Hick's law; progressive disclosure |
| Effort | M |
| Validation | V-11, V-12 |
| Status | Partly implemented 2026-12-04: lists renamed "Academic Projects" / "Professional Projects" (owner decision), newest first, free-text filter with `?q=`. Unified index and facets still proposed |

### DDR-106 — Honest research labelling and artefacts
| Field | |
|---|---|
| Existing design | "Research & publications" band of 21 items; no links on any project; repeated decorative chart on paper pages |
| Observed problem | Overclaim; nothing verifiable (CONT-01, CONT-02) |
| Proposed decision | Split Research (capstone, papers, theses) from Coursework; never call coursework a publication; add artefact links (PDF, repo, slides) or "available on request"; remove the decorative teaser chart |
| Alternatives | Keep one list with a "Coursework" tag (acceptable interim) |
| Trade-offs | Research section looks smaller — but more credible |
| Principle | Claims match evidence |
| Effort | S (labels, chart) + M (gathering artefacts) |
| Validation | V-13–V-15; review by one academic reader |
| Status | Partly implemented 2026-12-04: labels and chart done; artefact links need the owner |

### DDR-107 — Mobile navigation
| Field | |
|---|---|
| Existing design | Four links squeezed; name and CTA hidden; overflow at 320 px |
| Proposed decision | < 560 px: brand (portrait + name) · "Contact" button · "Menu" disclosure revealing nav links as full-width 48 px rows |
| Alternatives | Two-row header (simpler, taller) |
| Principle | 1.4.10; Fitts's law |
| Effort | M |
| Validation | V-07, V-08 |
| Status | Implemented 2026-12-04 (breakpoint 900 px) |

### DDR-108 — Reduce workspace metaphors
| Field | |
|---|---|
| Existing design | Comment bubbles authored "You"; experience as bell notifications; cursors |
| Proposed decision | Keep the comment bubble as a "margin note" styled annotation authored by initials; experience becomes a plain role/org/date timeline; cursors only in the desktop hero |
| Principle | Clarity; cognitive load |
| Effort | S |
| Validation | V-16 |
| Status | Implemented 2026-12-04 |

### DDR-109 — Self-hosted, subset assets
| Field | |
|---|---|
| Existing design | Tabler webfont from CDN (≈ 400 KB CSS + fonts) for 16 icons; Google Fonts render-blocking |
| Proposed decision | Inline SVG sprite of used icons; self-host Inter and Instrument Serif subsets with preload and `font-display: swap` |
| Effort | M |
| Validation | V-20, V-21 (Lighthouse lab) |
| Status | Partly implemented 2026-12-04: icon CSS non-blocking; sprite and self-hosted fonts still proposed |

### DDR-110 — Form field contrast
| Field | |
|---|---|
| Existing design | Input border #d4d4d8 (1.48:1) |
| Proposed decision | `--color-input-border` #71717a (4.83:1 light, ≥ 3.8:1 on dark surfaces) |
| Effort | S |
| Validation | V-10 |
| Status | Implemented 2026-12-04 |

### DDR-111 — "Academic Projects" and "Professional Projects" as collection names
| Field | |
|---|---|
| Date | 2026-12-04 |
| Category | Information architecture / labels |
| Existing design | "Research" (nav) / "Work" (nav) and six other names for the same collections |
| Decision | Owner decision: the academic collection is titled **Academic Projects**. "Work" becomes **Professional Projects** so the pair reads as parallel. Card eyebrow and filter pill say "Academic" / "Professional" |
| Rationale | Accurate (most items are coursework and capstone work, not research publications); parallel labels reduce recall load |
| Alternatives considered | One "Projects" index with track filters (DDR-105, still open) |
| Trade-offs | Longer nav labels; handled by the mobile menu below 900 px |
| Status | Implemented 2026-12-04 |

### DDR-112 — First-visit welcome dialog (owner decision)
| Field | |
|---|---|
| Date | 2026-12-04 |
| Category | Onboarding |
| Page/component | Home only (`partials/welcome_modal.html`, `js/welcome.js`) |
| Existing design | No dialog (DDR-102) |
| Decision | Owner asked for the welcome dialog back, on the first visit to the landing page only |
| How it follows the principles | **Identity first:** the portrait and the name (dialog title, serif) sit together at the top, then the role and status line, then the actions. **One primary action:** "Explore the site" (autofocus) closes the dialog; Resume is secondary. **Tone:** the "hire me" joke is kept as a small italic aside after the actions, not as the title. **Restraint:** it shows once per browser (`localStorage`), never on deep links (URL hash), never on other pages; if storage is blocked it stays closed. **Accessibility:** native `<dialog>` with `aria-labelledby`/`aria-describedby`; placed first in `<body>` so after it closes the next Tab reaches the skip link; 44 px close button; Escape and backdrop click close it; motion only under `prefers-reduced-motion: no-preference`; page scroll locked while open |
| Trade-offs | Still interrupts a first-time visitor once (the cost DDR-102 removed); accepted by the owner for memorability and to surface resume tailoring |
| Validation | Browser 2026-12-04: opens on first visit, not on reload, not on `/#academic`; focus starts on "Explore the site"; Escape then Tab lands on the skip link; axe 0 violations with it open (light 1280 px, dark 390 px); no horizontal overflow at 390 px. Tests: `test_home_welcome_dialog`, `test_welcome_dialog_only_on_home` |
| Status | Implemented 2026-12-04 |
