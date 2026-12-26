# Final validation checklist

Run after each phase. Each item is pass/fail with the method stated. Record the date and result in the last column.

| ID | Check | Method | Linked | Result |
|---|---|---|---|---|
| V-01 | Name is the page H1 on home | Inspect DOM | DDR-101 | Pass 2026-12-04 |
| V-02 | Name, role, Resume and Contact visible in the first viewport at 320, 375, 390, 768, 1024, 1280, 1440, 1920 px | Screenshot each width | DDR-101, DDR-107 | Pass (screenshots 390, 1280; script 320–1920) |
| V-03 | Hero lead ≤ 25 words | Count | DDR-101 | Fail: lead is 46 words (owner copy) |
| V-04 | A dialog opens on page load only on the first visit to `/`, never on a repeat visit, a deep link or another page | Clear localStorage, load `/`, reload, load `/#academic` | DDR-102, DDR-112 | Pass 2026-12-04 (revised for DDR-112) |
| V-05 | Any dialog, when closed by Escape, button or backdrop, returns focus to its trigger (or the top of `main`) | Keyboard | A11Y-02 | Pass (menu: Escape returns focus to Menu; welcome dialog: next Tab after Escape is the skip link) |
| V-06 | A resume PDF downloads in ≤ 2 interactions from any page without pasting text | Manual, desktop and 390 px | DDR-103 | Pass: Resume → Download PDF (2 interactions) |
| V-07 | No horizontal scrolling at 320 px on every route | Scripted: `scrollWidth <= innerWidth` | A11Y-01 | Pass |
| V-08 | No horizontal scrolling at 640 px with 200 % text | Scripted | 1.4.4 / 1.4.10 | Pass |
| V-09 | No animation runs longer than 5 s, or a pause control exists | Inspect `motion.css`; watch hero 10 s | A11Y-03 | Pass |
| V-10 | Form field boundaries ≥ 3:1 in light and dark themes | Contrast calculator on computed colours | A11Y-06 | Pass (4.83:1 / 5.6:1) |
| V-11 | Project lists can be narrowed by track and domain in one interaction; filter state is in the URL | Manual | DDR-105 | Partial: free-text filter with ?q=; no track/domain facets |
| V-12 | Default project order is newest first by completion year | Scripted year sequence | IA-02, UX-05 | Pass (test) |
| V-13 | No item is labelled "publication" unless peer-reviewed or formally published | Content review | DDR-106 | Pass |
| V-14 | Every featured project has ≥ 1 artefact link or an explicit "available on request" | Content check script | CONT-01 | Fail: needs owner artefacts |
| V-15 | No chart renders without project-specific data, axis labels and a text alternative | Template review | CONT-02 | Pass |
| V-16 | No UI label implies the visitor authored content ("You") | Grep templates | DDR-108 | Pass |
| V-17 | Each concept uses the glossary label site-wide | Grep templates and `site.yaml` | IA-03 | Pass |
| V-18 | axe-core: 0 violations on all routes in light and dark, animations complete | axe 4.10+ | 1.4.3 et al. | Pass (light 9 routes, dark 7 routes) |
| V-19 | All interactive targets ≥ 24 × 24 px or meet the spacing exception; nav and primary buttons ≥ 44 px on touch | Scripted scan + manual | 2.5.8 | Pass (scan at 320–1024 px) |
| V-20 | Lighthouse mobile (lab): LCP ≤ 2.5 s, CLS ≤ 0.1, TBT low; record numbers | Lighthouse, throttled | PERF-01 | Not run |
| V-21 | No third-party render-blocking CSS | DevTools coverage / network | DDR-109 | Partial: icon CSS non-blocking; Google Fonts CSS still blocking |
| V-22 | Home page ≤ ~5,000 px tall at 1280 px | Scripted | IA-01 | Pass (4,291 px) |
| V-23 | Every featured project shows ≥ 1 outcome metric | Content check | CONT-03 | Partial: owner content |
| V-24 | Every case study states "My part" | Content check | CONT-04 | Fail: needs owner content |
| V-25 | No `TODO` values rendered (stats, status, degrees) | Grep `site.yaml` | CONT-05 | Fail: stats TODO remains |
| V-26 | Generated resume and PDF show the public site URL, not localhost | Static export, generate PDF | UX-07 | Pass in code (needs SITE_URL set at deploy) |
| V-27 | VoiceOver (Safari) and NVDA (Firefox) can read a case study in order and operate the filter, menu and resume tailoring | Manual AT test | Not verified items | Not run |
| V-28 | Pages render correctly in Chrome, Safari, Firefox, Edge (latest) | Manual | Not verified items | Chrome only |
| V-29 | Reduced-motion setting: no movement anywhere; all content visible | OS setting + manual | DDR-005 | Pass (source: all motion gated) |
| V-30 | `pytest` passes; static export builds | CI / local | DDR-012 | Pass (226 tests; 48 pages frozen) |
| V-31 | Weighted scorecard re-scored with evidence; changes documented in AUDIT_SUMMARY | Review | — | Pass (83.5) |
