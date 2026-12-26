# Accessibility audit

Review date: 2026-12-04. Target: WCAG 2.2 Level A and AA. **This is not a conformance claim.** Automated tools find roughly a third of issues; screen-reader and cross-browser testing were not done.

## Method

- axe-core 4.10.2, all rule tags, on `/`, `/academic/`, `/professional/`, `/activities/`, `/resume/`, `/professional/nyc-battery-rollout/`, `/professional/kshiti-thane-rooftop-solar/`, `/academic/tinyml-thermostat/`, `/academic/theremin/`, and a 404, in dark theme at 1280 px; repeated for 4 routes in light theme. Scroll-reveal elements were forced visible before testing.
- Scripted reflow sweep at 320, 375, 390, 768, 1024, 1280, 1440, 1920 px.
- Text resize: root font-size 200 %. Text spacing: WCAG 1.4.12 override stylesheet.
- Manual keyboard check of the welcome dialog and focus ring.
- Target-size scan of all visible links and controls.
- Source review of templates, ARIA, motion CSS and JS.

## Results at a glance

| Check | Result |
|---|---|
| axe violations (dark, 9 routes) | **0** |
| axe violations (light, 4 routes) | 1 rule, 3 nodes on home, most likely captured mid-animation (see 1.4.3) |
| Reflow at 320 px | **Fails** on all 7 routes tested (page 342 px wide) |
| 200 % text at 1280 px | Passes (no overflow, no clipping) |
| 200 % text at 640 px | **Fails** (+329 px horizontal overflow from nav) |
| Text spacing (1.4.12) | Passes (no clipped content) |
| Focus visible | Passes: 2 px solid ink outline, offset 2 px |
| Focus after dialog close | **Fails** (focus on `<body>`, next Tab → footer) |
| Reduced motion | Honoured: all motion inside `prefers-reduced-motion: no-preference` |

## Compliance matrix

Status: **Pass** (tested, no issue found) · **Fail** · **Partial** · **Not verified** · **N/A**.

| Criterion | Level | Status | Evidence / notes | Issue |
|---|---|---|---|---|
| 1.1.1 Non-text content | A | Pass (partial) | Portrait alt = "Portrait of {name}"; decorative icons `aria-hidden`. Hero tool icons are hidden from AT but shown visually without labels (not a failure, a clarity issue) | UX-08 |
| 1.3.1 Info and relationships | A | Pass | Landmarks (header/nav/main/footer), `dl` for metrics and facts, `ol` for publications, labelled sections | — |
| 1.3.2 Meaningful sequence | A | Pass | Hero headline first in DOM; collage placed by CSS grid | — |
| 1.3.5 Identify input purpose | AA | N/A | No personal-data inputs | — |
| 1.4.1 Use of colour | A | Pass (watch) | Track colour always paired with text ("Research"/"Professional" eyebrow). Keep it that way | — |
| 1.4.3 Contrast (minimum) | AA | Pass (re-verify) | axe flagged `.phone__metric-value` 4.36:1 and a `time` 3.97:1 in light theme, but the rendered colours (#26837c, #7f7f86) are lighter than the tokens: the source pair #0f766e on #f0fdfa calculates to 5.25:1, so both readings were very likely taken mid fade-in. Re-run after animations finish | A11Y-04 |
| 1.4.4 Resize text | AA | Partial | 200 % OK at 1280 px; overflow at 640 px (counts under 1.4.10 too) | A11Y-01 |
| 1.4.10 Reflow | AA | **Fail** | 342 px content at 320 px viewport; `nav__links` overflow | A11Y-01 |
| 1.4.11 Non-text contrast | AA | **Likely fail** | Card borders are decorative; `.input` border is `--color-line-strong` #d4d4d8 on #ffffff = **1.48:1** (calculated from source), below 3:1 for a form field boundary | A11Y-06 |
| 1.4.12 Text spacing | AA | Pass | No clipping with override | — |
| 1.4.13 Content on hover/focus | AA | N/A | No tooltips | — |
| 2.1.1 Keyboard | A | Pass (partial) | All controls are native links/buttons/details; Quick Peek operable | — |
| 2.1.2 No keyboard trap | A | Pass | Dialog closes with Escape and buttons | — |
| 2.2.2 Pause, stop, hide | A | **Likely fail** | Hero `drift` (9 s) and `wander` (12 s) loop infinitely; no control for users without the reduced-motion setting | A11Y-03 |
| 2.3.1 Three flashes | A | Pass | No flashing | — |
| 2.4.1 Bypass blocks | A | Pass | Skip link to `#main` (`tabindex=-1`) | — |
| 2.4.2 Page titled | A | Pass | "{Page} · {Name}" on every route | — |
| 2.4.3 Focus order | A | **Fail** | Welcome dialog close leaves focus at end of DOM | A11Y-02 |
| 2.4.4 Link purpose (in context) | A | Pass | Link chips add visually-hidden project context | — |
| 2.4.6 Headings and labels | AA | Pass (partial) | One H1 per page; home H1 is a long sentence rather than a label | UX-02 |
| 2.4.7 Focus visible | AA | Pass | `:focus-visible` outline | — |
| 2.4.11 Focus not obscured (minimum) | AA | Pass (spot-check) | `scroll-padding-top` accounts for the sticky header | — |
| 2.5.3 Label in name | A | Pass | Visible text = accessible name; close button "Close and explore the site" includes no visible text | — |
| 2.5.8 Target size (minimum) | AA | Pass (probable) | Footer links 17 px and "All research/All work" 22 px tall but spaced; meet the spacing exception on inspection — verify | A11Y-05 |
| 3.1.1 Language of page | A | Pass | `lang="en"` | — |
| 3.2.3 Consistent navigation | AA | Pass | Same header and footer on all pages | — |
| 3.2.4 Consistent identification | AA | Partial | Same destinations labelled differently ("Work" / "All work" / "Professional") | IA-03 |
| 3.2.6 Consistent help | A | Pass | Contact in footer on every page | — |
| 3.3.1 Error identification | A | Pass | JD length error in text, `aria-invalid`, live region | — |
| 3.3.2 Labels or instructions | A | Pass | Visible labels; hint text | — |
| 4.1.2 Name, role, value | A | Pass | `aria-pressed` on filters and length toggles; `dialog` labelled | — |
| 4.1.3 Status messages | AA | Pass | `aria-live="polite"` for filter count and resume status | — |
| Dialog pattern (APG) | — | Partial | Native `<dialog>` with `showModal`; initial focus OK; return focus missing; auto-open on load is discouraged | A11Y-02, UX-01 |

## Additional findings

- **A11Y-06 (P2):** form input borders use `--color-line-strong`; on white this calculates to 1.48:1, below the 3:1 needed for a component's identifying boundary (1.4.11). The textarea has a visible label, so the risk is moderate. Recommend a `--color-input-border` token at ≥ 3:1 (e.g. zinc-500 `#71717a` ≈ 4.8:1 on white).
- **Motion:** Scroll reveal hides content (`opacity: 0`) until it intersects; there is a 3-second safety fallback and a print override. Good practice.
- **View transitions** are gated on reduced motion. Good.
- **Screen-reader experience of a case study (source-based expectation, not tested with AT):** heading outline is clean (H1 → H2 sections → H3 decisions); decision options are a labelled list with the chosen item marked by a visible "Chosen" tag (text, not colour only); metrics are `dt`/`dd` pairs. Expected to read well. **Verify with VoiceOver and NVDA.**

## Not verified

Screen readers (VoiceOver, NVDA, TalkBack); Windows High Contrast / forced colours; Safari, Firefox, Edge; zoom via browser UI (only CSS font-size was simulated); speech input; real touch targets on devices; the generated PDF's accessibility (tagging, reading order) — jsPDF output is usually untagged, so the PDF itself is likely not accessible; EN 301 549 and Section 508 map to the WCAG items above for web content and were not assessed separately.
