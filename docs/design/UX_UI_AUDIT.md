# Detailed UX/UI audit

Review date: 2026-12-04. Evidence is tagged **[R]** rendered (observed in the browser), **[S]** source (read in code), or **[A]** automated (axe-core or scripted measurement). Observations, interpretations and recommendations are kept in separate columns or labelled paragraphs.

## 1. Inventory

### Routes

| Route | Template | Purpose | Notes |
|---|---|---|---|
| `/` | `main/index.html` | Home: hero, stats, services, selected work, research band, experience, contact, welcome dialog | 8,082 px tall at 1280 px; 14,563 px at 320 px [A] |
| `/academic/` | `projects/list.html` | All 21 academic projects | No filter or sort controls |
| `/professional/` | `projects/list.html` | All 20 professional projects | No filter or sort controls |
| `/academic/<slug>/` | `projects/academic.html` | "Paper" layout | Narrow column, serif title |
| `/professional/<slug>/` | `projects/professional.html` | "Case study" layout | Wide, facts box, sans title |
| `/activities/` | `main/activities.html` | Judging, reviewing, leadership | 1 item published |
| `/resume/` | `main/resume.html` | Quick Peek: JD-tailored resume + PDF | Requires JS; requires a pasted JD |
| 404 | `main/404.html` | Not found | Friendly, links home |
| `/api/chat` | `ai/routes.py` | Future chat (flagged off) | Widget hidden unless `ENABLE_CHAT` |

### Global elements
- **Header** (`partials/nav.html`): portrait + name, Research · Work · Activities · Quick Peek, "Let's talk" button → `/#contact`. Sticky, 64 px.
- **Footer** (`partials/footer.html`): name, the four nav links, Email, LinkedIn.
- **Welcome dialog** (`partials/welcome_modal.html`): opens once per browser session on `/` unless the URL has a hash.
- **Skip link** to `#main`.

### Components (from `components/*.html` and CSS)
Button (primary, default, small), pill (filter toggle), link chip, tag, card (+ interactive), project card (academic/professional variants), metric tile and `metrics` group (pair, large), service card, publication row, decision card, option list, comment bubble, avatar, cursor, code card, figure card, phone mock, tool tile, notification row, stat tile, facts list, back link, eyebrow, page header, prose, resume document, toolbar, field label/hint/error.

### Foundations
- **Type:** Inter 400/500/600 (UI and body), Instrument Serif 400 + italic (display), system mono. Scale `--text-xs` 12 px → `--text-display` clamp(41.6–76 px). Body 16 px / 1.6.
- **Colour:** zinc neutrals; violet `#6d28d9` = academic, teal `#0f766e` = professional, grey = neutral; full dark theme; `.inverse` scope for the research band.
- **Space:** 8 steps, 4 px → 64 px, plus fluid gutter. Containers 80 rem and 46 rem.
- **Shape:** radii 8 / 14 / pill; hairline borders; "no shadows or gradients" by stated rule.
- **Motion:** 160/320/700 ms; hover lift; hero float-in + infinite drift; scroll reveal; cross-document view transitions; all under `prefers-reduced-motion: no-preference`.
- **Breakpoints (in use):** 420, 520, 700, 760, 960, 1100 px (no tokens; hard-coded).
- **External assets:** Google Fonts (2 families), Tabler Icons webfont 3.50.0 (235 KB CSS + 7 woff2 subsets ≈ 162 KB) for 16 distinct icons [A]; jsPDF on `/resume/`.

## 2. Page-by-page findings

### 2.1 Home `/`

**Observations**
- [R] First visit: a modal covers the page. Title: "Enter at your own risk, or you may end up hiring me!"; right half is the Quick Peek JD form. Focus starts on "Explore".
- [R] Hero H1 is the 50-word `site.headline` sentence set in display serif, centred. The name appears only as small nav text; the role appears in a 14 px pill above.
- [R] At 1280 px, the hero collage (code card, figure card, comment bubble, phone mock) surrounds the headline. The code card truncates lines ("forecast" is clipped). The phone mock is partly transparent during its float-in.
- [R] At 390 px: no name visible (nav name is visually hidden below 520 px), no "Let's talk" (hidden below 700 px). The first screen is the headline, six unlabelled icon tiles, and the figure card.
- [S] Six hero icons (`hero.tools`) are `aria-hidden` and unlabelled: sighted visitors see unexplained glyphs.
- [R] Stats: "4 Startups I've worked in", "21 Academic and research projects", "20 Professional case studies", "2 & 20 Countries & US states". `site.yaml` marks the last as `TODO: confirm`.
- [R] "Research & publications" band lists **all 21** academic projects, inverse-coloured (a bright light slab in dark mode). Order is not chronological (2024, 2026, 2016, 2026 …) [A].
- [R] Experience is rendered as a stack of "notifications" with bell icons.
- [R] Project cards and the hero carry chat-style "comment" bubbles authored "You · 2026".

**Interpretation.** The page contains strong proof (metrics on professional cards, decisions) but sequences it after decoration and a modal. Stats count *projects* rather than outcomes, so they measure volume, not impact. The "You" author label reads as if the visitor wrote the comment.

**Recommendations.** See UX-01, UX-02, UX-04, IA-01, CONT-01, CONT-05 below.

### 2.2 Research list `/academic/` and Work list `/professional/`

**Observations**
- [R] Shared `page_header` (back link "Home", eyebrow, serif title, lead). Then 21 or 20 cards in a two-column grid. 4,799 px / 5,273 px tall at 1280 px; ~10–14 k px at 320 px [A].
- [S] Sort order comes from `order` then year in content; result is not strictly chronological.
- [R] Academic cards: venue, authors, summary. Professional cards: role · team, summary, two metric tiles. Many academic cards have no outcome (9 of 21 have zero outcomes) [A].
- [S] No links on any project (0 of 41 have a `links` entry) [A].

**Interpretation.** Lists are long enough that visitors need a way to narrow them (by domain such as Energy / Data & AI / Education research, by year, or by "has measurable outcome").

### 2.3 Academic detail ("paper") e.g. `/academic/tinyml-thermostat/`

**Observations**
- [R] Back link "All research", eyebrow = venue, serif title, authors, timeline · role, then a **teaser figure** with bars and "Key results" metric tiles, then Abstract, Problem, Key decisions, body (How it developed, Research questions, Approach, Results, What I'd do differently), skills.
- [S] The teaser bars are `site.hero.figure_bars` — the same five values (10, 21, 58, 60, 94) on every academic project with outcomes (`projects/academic.html:701`). They are `aria-hidden` and unlabelled.
- [R] Card year shows 2024 (start of timeline) while the venue says 2026.

**Interpretation.** The written structure is a model case study for a research audience. The repeated chart looks like data but is not; to a professor it signals decoration passed off as evidence. Year semantics (start vs completion) vary.

### 2.4 Professional detail ("case study") e.g. `/professional/nyc-battery-rollout/`

**Observations**
- [R] Back link "All work", eyebrow "Case study · David Energy", large sans title, lead summary, facts box (Role, Team, Timeline, Organization), skill tags, The problem, Decisions (grid), Outcomes (large metric tiles), body sections, links footer (empty here).
- [R] Role strings can be long ("Customer Success Engineer, Energy and Systems (battery field implementation)"), which wrap to four lines on 320 px.

**Interpretation.** Strongest page type on the site. Missing: an explicit "My contribution" line distinct from team outcome, and artefacts (redacted dashboards, screenshots, documents).

### 2.5 Activities `/activities/`
- [R] One activity (Detroix 2016 student council). Group header "Leadership 1".
- **Interpretation:** a top-level nav slot for one 2016 item dilutes the nav and draws attention to thinness. Fold into Experience or the project index until there are ≥ 3 items.

### 2.6 Quick Peek `/resume/`
- [R] Paste JD (or "Use a sample") → One-page or Elaborate. Sample produced "Tailored for Energy Engineer: 6 matching projects, fitted to one page." Role select lists 8 target roles. Download PDF button appears.
- [R] After generation, focus stays on `<body>`; the status is announced through `aria-live`.
- [R] Contact line on the generated resume shows `localhost:5050` in development. Must be verified on the static export.
- [S] No path to a resume without a JD.
- **Interpretation:** a memorable, useful feature, but it is the *only* resume. A recruiter with no JD at hand, or on a phone, hits friction immediately. The label "Quick Peek" gives no information scent for "resume".

### 2.7 404
- [R] Friendly; back link and primary button both go home. Comment bubble says the homepage, Research and Work pages list everything. Fine.

## 3. Issue register

Severity: P0 critical · P1 high · P2 medium · P3 low · P4 enhancement. Effort: S (< 2 h), M (½–2 days), L (> 2 days).

| ID | Page / component | Description | Evidence | Audience | Standard / principle | Sev | Recommendation | Effort | Acceptance criteria |
|---|---|---|---|---|---|---|---|---|---|
| A11Y-01 | All pages / nav | Horizontal overflow at 320 px | [A] scrollWidth 342 at 320 on 7/7 routes; 640 px + 200 % text → +329 px | Mobile, low-vision | WCAG 1.4.10 (AA) | P1 | Wrap nav or move links into a disclosure menu below ~560 px | S–M | No horizontal scroll at 320 px on every route; no overflow at 640 px with 200 % text |
| A11Y-02 | Home / welcome dialog | Focus not returned on close | [R] After Escape, active = `BODY`; next Tab → footer link at scrollY 7286 | Keyboard, SR | WCAG 2.4.3 (A) | P1 | On close, focus the skip link or `#main`; or remove auto-open (UX-01) | S | After closing by any means, next Tab reaches the first nav link |
| UX-01 | Home / welcome dialog | Auto-opening modal blocks first view; joking title | [R] screenshot; `quickpeek.js:84` | All, esp. recruiters, executives | Nielsen #3 user control; credibility | P1 | Don't auto-open. Put Quick Peek as an inline hero action and a nav item "Resume" | S | No modal on first load; Quick Peek reachable in ≤ 1 click from hero |
| UX-02 | Home / hero, nav | No name or role in H1; 50-word headline; name hidden < 520 px; CTA hidden < 700 px | [R] 390 px screenshot; `sections.css:80–104` | Recruiters, general | 5-second test; F-pattern; recognition over recall | P1 | H1 = name; a 1-line role statement; 1 proof line; primary actions (Resume, Contact) visible at all widths | S–M | At 320–1920 px, name, role and both actions are visible in the first viewport |
| UX-03 | Global / resume | No static resume; only a JD-tailored generator labelled "Quick Peek" | [R] `/resume/`; nav | Recruiters, mobile | Information scent; Jakob's law | P1 | Add "Resume" nav item → page with "Download PDF" (default) and "Tailor to a job description" (Quick Peek) | M | A resume PDF downloads in ≤ 2 interactions from any page without pasting text |
| CONT-01 | Home band, `/academic/` | "Research & publications" lists 21 items, mostly coursework; no peer-reviewed outputs; no artefact links | [A] venues are course codes; 0/41 projects have `links` | Research institutions | Credibility; accuracy | P1 | Rename to "Research & coursework" or split "Research" (capstone, papers) from "Coursework"; link PDFs/slides/code where they exist; show ≤ 5 on home | S (labels) / M (artefacts) | No item is labelled a publication unless it is one; every featured item links to ≥ 1 artefact or states why not |
| CONT-02 | Academic detail / teaser | Same decorative bar chart on every academic page | [S] `projects/academic.html:701` uses `site.hero.figure_bars` | Research, engineering | Data integrity; data-ink | P1 | Remove; show the metrics alone, or a real per-project figure with axes and caption | S | No chart appears without project-specific data, labels and a text alternative |
| A11Y-03 | Home / hero | Infinite drift/wander animations without pause | [S] `motion.css` `drift 9s infinite`, `wander 12s infinite` | Vestibular, attention | WCAG 2.2.2 (A) | P2 | Play drift once, or stop after ≤ 5 s, or add a pause control | S | No auto-motion > 5 s without a control |
| A11Y-06 | Quick Peek, welcome / `.input` | Form field border 1.48:1 against background | [S] `#d4d4d8` on `#ffffff`, calculated | Low vision | WCAG 1.4.11 (AA) | P2 | Add `--color-input-border` ≥ 3:1 (e.g. `#71717a`) in both themes | S | Input boundaries ≥ 3:1 in light and dark |
| IA-01 | Home | Page too long; research band repeats all academic items | [A] 8,082 px desktop / 14,563 px at 320 | All | Progressive disclosure; cognitive load | P2 | Cap band at 4–5 items + "All research"; drop or merge Services and Stats into hero proof | M | Home ≤ ~5,000 px at 1280 px; each section has one job |
| IA-02 | Lists | 20–21 cards with no filter, sort or grouping; order not chronological | [A] year sequence on `/academic/` | Engineering, research | Hick's law; findability | P2 | Single Projects index with track + domain filters and year sort; group by year | M | A visitor can narrow to a domain in 1 interaction; default order newest first |
| IA-03 | Global | Inconsistent names for the same things | See [consistency matrix](CONSISTENCY_MATRIX.md) | All | Consistency (Nielsen #4) | P2 | Adopt one glossary (see IA doc) | S | Each concept has one label site-wide |
| IA-04 | Nav / Activities | Top-level page with 1 item | [R] | All | Hick's law | P2 | Fold into About/Experience until ≥ 3 items | S | Nav has ≤ 5 items, each with substantial content |
| IA-05 | Nav (mobile) | No mobile nav pattern; four links squeezed; CTA hidden | [R] 320/390 px | Mobile | Fitts's law; 2.5.8 | P2 | Disclosure menu or two-row nav; keep "Contact" visible | M | All nav items ≥ 44 px tall on touch; no overflow |
| UX-04 | Cards, hero, contact | "You · 2026" comment bubbles; bell-icon "notifications" for career history; cursors labelled Researcher/Engineer | [R] | All | Cognitive load; clarity | P2 | Rename author to the person's initials/name or "Note"; render experience as a plain timeline with role, org, dates | S | No UI label implies the visitor authored content |
| CONT-03 | Projects | 9/21 academic and 1/20 professional projects have no outcomes | [A] | Ops, exec, research | Impact over activity | P2 | Add an outcome or a clear "What I learned/delivered" line; demote items without either | M (content) | Every featured project has ≥ 1 outcome |
| CONT-04 | Case studies | Individual contribution not separated from team outcome | [R] | Engineering, exec | Ownership signal | P2 | Add "My part" field shown in the facts box | M | Every case study states the person's own contribution |
| PERF-01 | Global | Render-blocking third-party CSS: 235 KB icon CSS + 7 font subsets for 16 icons; Google Fonts | [A] | Mobile, slow networks | CWV LCP | P2 | Inline the 16 icons as SVG sprite or self-host a subset; self-host fonts with `font-display: swap` and preload | M | Lighthouse mobile LCP ≤ 2.5 s (lab); no third-party render-blocking CSS |
| CONS-01 | Detail pages | Two header systems (paper vs case) diverge in container, title font and size | [R] | All | Consistency | P3 | Keep the two-mode idea but share one header macro with a variant | S | Both detail headers built from one macro |
| A11Y-04 | Home / phone mock, experience | axe reported 4.36:1 and 3.97:1 in light theme; token pairs calculate to ≥ 5.25:1, so readings were probably mid fade-in | [A] + [S] | Low vision | WCAG 1.4.3 | P3 (verify) | Re-run axe with animations complete; no change expected | S | axe 0 contrast issues after animations settle |
| A11Y-05 | Footer, "All research/All work" | Targets 17–22 px tall | [A] | Motor | WCAG 2.5.8 (spacing exception likely applies) | P3 | Give footer links 24 px+ min-height | S | All targets ≥ 24 × 24 px or meet spacing exception, verified |
| UX-05 | Cards | "Year" means start on some projects, end on others | [R] TinyML shows 2024, venue 2026 | Research | Consistency | P3 | Define year = completion (or show range) | S | Card year matches the timeline end |
| UX-06 | Quick Peek | Focus stays on body after generation | [R] | Keyboard, SR | 2.4.3 (advisory) | P3 | Move focus to the resume heading after render | S | Focus lands on the resume heading |
| UX-07 | Quick Peek | Generated resume shows `localhost:5050` | [R] dev only | Recruiters | Accuracy | P3 (verify) | Use a configured canonical URL | S | Static export shows the public URL |
| UX-08 | Hero | Unlabelled tool icons | [S] `aria-hidden` list | Sighted visitors | Recognition over recall | P3 | Label them or remove | S | Every visible icon has a visible label or is removed |
| UX-09 | Home / research band | Inverse band in dark mode becomes a large bright slab | [R] | Dark-mode users | Visual comfort | P3 | Keep inverse only in light theme, or use a surface tint in dark | S | No full-width luminance jump > 10:1 in dark theme |
| CONT-05 | Stats | `TODO: confirm` values live; stats measure count not impact | [S] `site.yaml` | Exec, recruiters | Accuracy | P3 | Confirm or remove; prefer outcome stats (units deployed, buildings, % savings) | S | No TODO values rendered |
| SEO-01 | Global `<head>` | No Open Graph, canonical, or `Person` JSON-LD | [S] `base.html` | Anyone sharing a link | Discoverability | P4 | Add OG title/description/image, canonical, JSON-LD | S | LinkedIn post preview shows name, role, image |
| CONS-02 | CSS | Hard-coded sizes outside the scale (0.6875, 0.8125, 0.9375, 1.75, 1.5 rem) and breakpoints | [S] | Maintainers | Maintainability | P4 | Add tokens or snap to scale | S | No raw rem sizes in component CSS except tokens |

## 4. Usability analysis summary (Nielsen heuristics)

| Heuristic | Assessment |
|---|---|
| 1 Visibility of system status | Good: filter status and resume status announced via live regions |
| 2 Match with real world | Mixed: "Quick Peek", "Work" vs "Professional", workspace metaphors |
| 3 User control and freedom | Weak on first visit (auto modal); good elsewhere (back links) |
| 4 Consistency and standards | Mixed; see matrix |
| 5 Error prevention | Good: JD length validated with clear message |
| 6 Recognition over recall | Weak: unlabelled icons; track colours carry meaning without legend beyond the filter pills |
| 7 Flexibility and efficiency | Weak on lists: no filtering; good on Quick Peek |
| 8 Aesthetic and minimalist design | Hero collage and comment bubbles add non-essential content |
| 9 Error recovery | Good 404 |
| 10 Help | Quick Peek hint text is clear |
