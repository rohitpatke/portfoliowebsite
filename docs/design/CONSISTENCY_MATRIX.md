# Cross-page consistency matrix

Review date: 2026-12-04. Pages compared: Home, Research list, Work list, Activities, Quick Peek, paper detail, case-study detail, 404.

| Design element | Expected standard | Pages affected | Inconsistency | Severity | Recommendation |
|---|---|---|---|---|---|
| Name for academic work | One label | Nav "Research"; list eyebrow "Academic projects"; home band "Research & publications"; card eyebrow "Academic"/type label; filter pill "Research"; detail back link "All research"; resume section "Research & Projects" | 6 labels for one collection | P2 | "Research" for the collection; "Coursework" as a sub-type; never "publications" unless peer-reviewed |
| Name for professional work | One label | Nav "Work"; list eyebrow "Professional projects"; filter pill "Professional"; detail eyebrow "Case study"; home "Selected work" (which mixes both tracks) | "Work" means professional in nav but both tracks on home | P2 | "Projects" for the combined index; "Professional" as the track label; "Case study" as the detail page type |
| Resume | One label | Nav/footer "Quick Peek"; contact "Tailored resume"; page H1 "A resume tailored to your role"; welcome "Quick Peek" | Brand name vs function | P1 (scent) | Nav "Resume"; feature name "Tailor to a job" inside it |
| Contact | One label | Nav "Let's talk"; section "Have a hard problem? Let's talk."; footer "Email"/"LinkedIn" | Acceptable | P4 | Keep; make nav CTA visible on mobile |
| Page header | `page_header()` macro | Lists, Activities, Quick Peek use it; paper and case detail use their own; 404 uses partial | Three header builds | P3 | One macro with `variant="page|paper|case"` |
| Back link target | Parent collection | Lists and Activities → "Home"; detail → "All research"/"All work"; 404 → "Home" plus a button to home | Redundant on 404; lists' back link to Home duplicates the brand link | P4 | Replace back links on top-level pages with breadcrumbs on detail pages only |
| Page title type | Display serif | Lists, Activities, Quick Peek, paper detail: serif. Case detail: **sans 600** at 4 rem. Home H1: serif sentence | Case study breaks the pattern | P3 | Intentional "paper vs case" contrast is defensible; document it (DDR-003) or unify on serif |
| Title sizes | Token scale | `--text-display` (lists), clamp(2.25–3.75) (paper), clamp(2.25–4) (case), clamp(1.6–2.5) (home H1), clamp(2.5–4) (contact) | Five display sizes, only one tokenised | P3 | Two display tokens: `--text-display` and `--text-display-sm` |
| Container width | 80 rem / 46 rem | Paper body narrow (46 rem); case body wide (80 rem) with prose capped at 42 rem; Quick Peek 56 rem; experience 46 rem | Three reading widths (42, 46, 56 rem) | P3 | Two measures: prose 42 rem, document 56 rem |
| Card | `.card` | Project, service, decision, activity, resume JD, stat (own border/radius), metric (radius-sm), notification (radius-lg) | Stat and notification re-implement card | P3 | Build all from `.card` + modifiers |
| Metrics | `.metrics` / `.metric` | Cards (pair), paper teaser, case (large), activities, phone mock (own markup), stats band (own markup) | Two parallel number components (`stat`, `phone__metric`) | P3 | One `metric` component with size variants |
| Radius | sm 8 / lg 14 / pill | Comment bubble 14/14/14/4; cursor label 4/8/8/8; prose code 4; figure bars 4; phone 1.5 rem | 4 px and 24 px values outside the tokens | P4 | Add `--radius-xs: 4px` or drop |
| Shadows | None (stated rule) | None found | Consistent | — | Keep |
| Icon set | Tabler, 1 style | Consistent outline icons; hero tool tiles unlabelled | Meaning varies (decoration vs action) | P3 | Icons only next to text, except recognised controls (close, external) |
| Hover states | Surface-2 fill or underline | Nav links fill; text links underline; cards lift 3 px + border; link chips fill | Three hover languages, each consistent within its type | — | Keep; document |
| Focus states | Global 2 px outline | Consistent; project cards use `::after` overlay outline | Consistent | — | Keep |
| Track colour | Violet = academic, teal = professional | Home hero comment uses academic; "Researcher" cursor violet, "Engineer" teal; welcome Quick Peek teal; portrait initials teal | Teal used for non-professional things (Quick Peek, initials) | P4 | Use neutral for site-level UI |
| Dates | One format | Cards "2024" (year); activity "2016"; paper meta "2024-01 – 2026-07"; case "Timeline 2024-10 – 2026-10"; resume "Oct 2024 – Oct 2026" | ISO-ish month strings on detail pages vs month names on resume | P3 | "Oct 2024 – Oct 2026" everywhere (clear internationally); year = completion on cards |
| Section numbering | 01–05 on home | Home only | Fine within page | — | Keep or drop; not used elsewhere |
| Comment bubbles | Author label | Hero, cards, contact, 404 all show "You" | Reads as the visitor | P2 | Use initials/name |
| Mobile header | Name + nav + CTA | Name hidden < 520 px; CTA hidden < 700 px; nav overflows < 340 px | Identity and CTA vanish | P1 | See IA-05 |
| Empty states | Instructional text | List and Activities empty states tell the *owner* to run scripts | Wrong audience if ever shown | P4 | Visitor-facing copy |

## Consolidation opportunities

1. **One header macro** with three variants (page, paper, case).
2. **One metric component** replacing `.stat`, `.phone__metric`, `.metric`.
3. **One card base** with modifiers for project, service, decision, activity, notification.
4. **Tokens to add:** `--text-display-sm`, `--measure-prose` (42 rem), `--measure-doc` (56 rem), `--radius-xs`, `--color-input-border`, breakpoint custom media (`--bp-sm` 520, `--bp-md` 760, `--bp-lg` 1100) documented even if CSS can't consume them in media queries.
5. **A glossary** (see [Information architecture](INFORMATION_ARCHITECTURE.md#glossary)) enforced in templates and `site.yaml`.
