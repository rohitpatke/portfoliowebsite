# Audit summary

Review date: 2026-12-04 · Scope: the whole site as served locally (`python run.py`, port 5050) plus its source (`app/`, `content/`).
Status: **Phases 1–3 and parts of 5–6 implemented on 2026-12-04** (see [Re-audit after implementation](#re-audit-after-implementation-2026-12-04)). The original findings below are kept as the baseline.

Companion documents: [UX/UI audit](UX_UI_AUDIT.md) · [Accessibility](ACCESSIBILITY_AUDIT.md) · [Consistency matrix](CONSISTENCY_MATRIX.md) · [Information architecture](INFORMATION_ARCHITECTURE.md) · [User journeys](USER_JOURNEYS.md) · [Design principles](DESIGN_PRINCIPLES.md) · [Design system](DESIGN_SYSTEM.md) · [Decision log](DESIGN_DECISION_LOG.md) · [Roadmap](IMPLEMENTATION_ROADMAP.md) · [Validation checklist](VALIDATION_CHECKLIST.md)

## How this was tested

| Method | Coverage | Evidence type |
|---|---|---|
| Source review | All templates, 5 stylesheets, all JS, `site.yaml`, 41 project files | Source |
| Rendered review | Home, both list pages, Activities, Quick Peek, 4 detail pages, 404 | Rendered (Chromium, in-app browser) |
| axe-core 4.10.2 | 9 routes in dark theme, 4 routes in light theme, at 1280 px | Automated |
| Reflow sweep | 7 routes × 8 widths (320–1920 px) | Automated, rendered |
| Text resize / text spacing | 200 % root font size; WCAG 1.4.12 spacing override | Automated approximation |
| Keyboard | Welcome dialog, Escape, focus order after close, focus ring | Manual |
| Quick Peek | Sample JD → one-page resume → result state | Manual |
| Performance | Resource inventory, CLS observer, LCP observer | Lab, **unreliable timings** (browser pane was hidden) |
| Tests | `pytest`: all 209 pass | Automated |

**Not verified:** Safari, Firefox and Edge; real screen readers (VoiceOver/NVDA); real-device touch; Lighthouse scores; field Core Web Vitals; the PDF download's file output; the static export (`scripts/freeze.py`); the deployed site. Simulated personas are not usability-study participants.

## Weighted score: 66 / 100 — "Functional but inconsistent"

| Category | Weight | Score | Weighted | Basis |
|---|---:|---:|---:|---|
| Professional identity and credibility | 10 % | 6.0 | 6.0 | Deep, honest content; but no name in the H1, a 50-word headline, an auto-opening joke modal, coursework labelled "publications" |
| Visual design and design language | 10 % | 7.5 | 7.5 | Coherent tokens, restrained two-track colour, serif/sans pairing; hero collage and "notification" metaphors add noise |
| Cross-page consistency | 10 % | 7.0 | 7.0 | Shared tokens and header macro; terminology and detail-page headers drift |
| Information architecture and navigation | 15 % | 5.5 | 8.25 | No resume link, opaque "Quick Peek" label, 20+ item lists with no filtering, one-item Activities page, 8 k px home |
| Accessibility | 15 % | 7.0 | 10.5 | axe: 0 violations on 9 routes; skip link, landmarks, reduced motion. Fails reflow at 320 px and loses focus after the dialog |
| Content hierarchy and communication | 10 % | 6.5 | 6.5 | Problem → decisions → outcomes is excellent; home page and hero copy bury it |
| Research and technical presentation | 10 % | 6.0 | 6.0 | Decision cards are a standout; 0 of 41 projects link to an artefact; a decorative bar chart appears on every paper page |
| Responsive design | 10 % | 6.5 | 6.5 | Good from 375 px; overflows at 320 px; name and CTA hidden on phones |
| Performance and interaction quality | 5 % | 7.0* | 3.5 | *Provisional: CLS 0.000 measured; LCP not trustworthy; 235 KB render-blocking icon CSS for 16 icons |
| Memorability and differentiation | 5 % | 8.0 | 4.0 | The JD-tailored resume is genuinely distinctive |
| **Total** | 100 % | | **65.75** | |

This is an internal framework, not a certified rating. Fixing the Phase 1–2 items alone is expected to move the score into the high 70s; that expectation is itself unverified until the [checklist](VALIDATION_CHECKLIST.md) is rerun.

## Five strongest design decisions (keep these)

1. **Decision cards** (question → options → chosen → why). They show engineering judgement directly, which is exactly what engineering leaders look for, and few portfolios do it. `components/cards.html:246`.
2. **Problem → Decisions → Outcomes case-study structure**, with outcomes as labelled metric tiles. Communicates impact, not responsibilities.
3. **A real token system** (`tokens.css`): one source for colour, type, space, radius and motion, with light/dark and an inverse scope; text colours chosen for AA.
4. **Accessibility and progressive-enhancement groundwork**: skip link, landmarks, `aria-current`, `aria-pressed`, live regions, filters hidden until JS runs, reveal fallback after 3 s, all motion gated on `prefers-reduced-motion`. axe found 0 violations on 9 routes.
5. **Quick Peek runs entirely in the browser** and says so. A distinctive, privacy-respecting feature that turns the portfolio into a tool for the recruiter.

## Five most significant weaknesses

1. **The first five seconds don't say who this is.** The H1 is a 50-word sentence with no name or role; on phones (< 520 px) the name is visually hidden and the contact button removed; on first visit a modal titled "Enter at your own risk, or you may end up hiring me!" covers the page.
2. **There is no plain resume.** The only resume path requires pasting a job description. A recruiter or mobile visitor who just wants a PDF can't get one; the nav label "Quick Peek" doesn't tell them it's a resume.
3. **Research credibility is overstated and unsupported.** "Research & publications" lists 21 items, most of them course assignments (course codes are the "venue"); none links to a paper, PDF, DOI, repository or slides. Every academic detail page shows the same decorative bar chart.
4. **Information architecture forces an academic/professional split** that the visitor has to understand first, then offers no filtering, sorting or grouping across 20–21 cards per list, and a top-level Activities page holding one item.
5. **Two WCAG AA failures**: content reflow at 320 px (nav overflows on every page) and focus loss after the welcome dialog closes (next Tab jumps to the footer).

## Critical accessibility issues

| ID | Criterion | Finding | Severity |
|---|---|---|---|
| A11Y-01 | 1.4.10 Reflow (AA) | Page is 342 px wide at a 320 px viewport on all 7 tested routes; nav links overflow | P1 |
| A11Y-02 | 2.4.3 Focus Order (A) | After Escape closes the welcome dialog, focus is on `<body>`; the next Tab lands on the footer "Research" link 7,286 px down | P1 |
| A11Y-03 | 2.2.2 Pause, Stop, Hide (A) | Hero pieces drift on infinite 9–12 s loops with no pause control (reduced-motion users are protected; others are not) | P2 |

No P0 issue was found: every page is reachable and operable.

## Overall professional impression

The substance is strong and unusually honest: real metrics, explicit trade-offs, named constraints. The engineering behind the site is careful. What holds it back is the framing around that substance: a clever but slow front door, labels that make visitors guess, and research claims that run ahead of the evidence shown. The work reads better than the site presents it.

## Recommended strategic direction

**"Evidence first."** Lead with who, what and proof; let the clever pieces (collage, Quick Peek, workspace motifs) support rather than gate.

1. Name + role + one-line proof in the H1 area; contact and resume visible on every viewport.
2. Replace the auto-opening modal with an inline Quick Peek entry point; add a static resume PDF.
3. Move from a "Research vs Work" split to one **Projects** index with track filters, plus a short **Research** page for genuine research (questions, methods, papers) distinct from coursework.
4. Fix the two AA failures and the motion control first; they are small changes.
5. Attach evidence: link reports, decks, code or redacted artefacts wherever they exist; remove the decorative chart from paper pages.

Next step: review the [roadmap](IMPLEMENTATION_ROADMAP.md) and mark which decisions in the [decision log](DESIGN_DECISION_LOG.md) are approved.


## Re-audit after implementation (2026-12-04)

Owner instruction: rename "Research" to **"Academic Projects"** and fix the critical issues. "Work" became **"Professional Projects"** to keep the pair parallel (glossary).

### What changed

| Issue | Change | Verified by |
|---|---|---|
| UX-01, A11Y-02 | Welcome dialog removed; later restored at the owner's request as first-visit only, with focus fixed (DDR-112) | Tests `test_home_welcome_dialog`, `test_welcome_dialog_only_on_home`; browser |
| UX-02 | H1 is the name; role pill, lead, "open to" line, **Resume** and **Contact** buttons in the hero at every width; collage only ≥ 1100 px and `aria-hidden` | Test; screenshots 390 / 1280 px |
| UX-03 | Nav item **Resume**; `/resume/` shows a default resume (`resume.default_role`) with **Download PDF** immediately; tailoring to a JD is a secondary panel; focus moves to the result after tailoring | Browser: resume visible on load, status text, focus on H2 |
| A11Y-01, IA-05 | Header is one row at 320–1920 px: brand + Contact + Menu (disclosure, `aria-expanded`, Escape returns focus); links wrap without JS | Scripted: no overflow on 7 routes × 8 widths; keyboard test |
| A11Y-03 | All motion finite (no `infinite`); cursors make one 2.4 s pass | `grep infinite` = 0 |
| A11Y-05 | Back links, text links, footer links, resume links, text buttons ≥ 24 px tall | Scripted target scan: 0 under 24 px at 320–1024 px |
| A11Y-06 | `--color-input-border` 4.83:1 light, 5.6:1 dark | Calculated |
| CONT-01 | "Research & publications" → "Academic Projects" (capped at 5 newest, link to all); "publication" no longer used as a label | Test |
| CONT-02 | Decorative bar chart removed from paper pages; "Key results" metrics remain | Test `test_no_decorative_chart_on_paper_pages` |
| IA-01 | Home is hero → stats → selected projects → academic band → contact: **4,291 px** at 1280 px (was 8,082) and 7,648 px at 320 px (was 14,563) | Scripted |
| IA-02 | Lists newest first by completion; filter box with `?q=` in the URL and a live count | Test; browser (`?q=python` → 5 of 21) |
| IA-03 | Glossary applied: Academic Projects / Professional Projects / Resume / About / Contact | Test `test_nav_labels` |
| IA-04 | New **About** page (what I do, experience timeline, education, organizations, activities); `/activities/` → 301 to `/about/#activities` | Tests |
| UX-04 | "You" → the owner's name on all margin notes; bell "notifications" → plain timeline | Template review |
| UX-05 | Card year = completion year; detail dates "Jan 2024 – Jul 2026" | Tests; browser |
| UX-07 | `SITE_URL` (or `FREEZER_BASE_URL`) sets the address on the resume and PDF | Source; dev still shows localhost because neither is set |
| UX-08 | Unlabelled hero tool icons removed | Template |
| UX-09 | Academic band stays dark in dark theme | Screenshot |
| CONS-01 | Paper and case titles share `--text-display-sm` serif | Screenshot |
| PERF-01 (partial) | Tabler icon CSS no longer render-blocking (preload + swap, `noscript` fallback) | Source |
| SEO-01 | Open Graph, Twitter card, `Person` JSON-LD; canonical and `og:url` when `SITE_URL` is set | Source |

Automated results after the change: **axe-core 0 violations on 9 routes (light) and 7 routes (dark)**; no horizontal overflow at any tested width; no overflow at 640 px with 200 % text; `pytest` 226 passed; static export builds 48 pages.

### Re-score: 83.5 / 100 — "Professional and highly effective"

| Category | Weight | Before | After | Why not 10 |
|---|---:|---:|---:|---|
| Professional identity and credibility | 10 % | 6.0 | 8.5 | Stats still include `TODO: confirm` values; target roles marked TODO in `site.yaml` |
| Visual design and design language | 10 % | 7.5 | 8.5 | Hero code card clips its lines; stat/metric/phone numbers still three components |
| Cross-page consistency | 10 % | 7.0 | 8.5 | Card and metric consolidation (Phase 3) not done |
| Information architecture and navigation | 15 % | 5.5 | 8.5 | Filter is free text, not track/domain facets; no unified `/projects/` index (kept the two-list split with the new names) |
| Accessibility | 15 % | 7.0 | 9.0 | No screen-reader (VoiceOver/NVDA) or forced-colours testing; the generated PDF is untagged |
| Content hierarchy and communication | 10 % | 6.5 | 8.0 | Hero lead is still 46 words; stats count projects rather than outcomes |
| Research and technical presentation | 10 % | 6.0 | 7.0 | **0 of 41 projects link to an artefact**; no "My part" field; 9 academic projects have no outcomes |
| Responsive design | 10 % | 6.5 | 9.0 | Not tested on real devices or Safari/Firefox |
| Performance and interaction quality | 5 % | 7.0* | 7.5* | *Still provisional: no Lighthouse run; webfonts not self-hosted or subset |
| Memorability and differentiation | 5 % | 8.0 | 8.0 | — |
| **Total** | | **65.75** | **83.5** | |

### What 100 would still need (not something code alone can do)

1. **Owner content:** artefact links (capstone PDF, repos, slides, redacted reports) on featured projects; a "My part" line per case study; outcomes for the 9 academic projects that have none; confirmed stats and target roles. The reviewer must not invent these.
2. **Testing that wasn't possible here:** VoiceOver and NVDA passes, Safari/Firefox/Edge, real phones, Lighthouse lab numbers, field Core Web Vitals after deployment.
3. **Remaining engineering:** SVG icon sprite and self-hosted fonts (PERF-01), one metric component, track/domain facets or a unified Projects index (DDR-105), a tagged/accessible PDF.

A score of 100 would also claim perfection that this framework can't verify; a well-evidenced 90+ is the realistic ceiling once items 1–3 are done.

### Files removed
`app/templates/partials/welcome_modal.html`, `app/static/js/quickpeek.js`, `app/templates/main/activities.html` (replaced by `main/about.html`), `app/templates/sections/home_services.html` and `home_experience.html` (moved into About). The first three were **untracked** (never committed), so git can't restore them; their contents are in this review session if needed.
