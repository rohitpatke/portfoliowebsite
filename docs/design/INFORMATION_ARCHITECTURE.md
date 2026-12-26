# Information architecture

Review date: 2026-12-04. Status: current state documented; proposed structure **awaiting approval**.

## Current structure

```
Home  (/)
├── hero · stats · What I do · Selected work (6, filterable) · Research & publications (all 21)
│   · Experience · Contact · [welcome dialog with Quick Peek]
├── Research      (/academic/)          21 cards → paper detail  (/academic/<slug>/)
├── Work          (/professional/)      20 cards → case detail   (/professional/<slug>/)
├── Activities    (/activities/)        1 item
└── Quick Peek    (/resume/)            JD-tailored resume + PDF
Footer: Research · Work · Activities · Quick Peek · Email · LinkedIn
```

### Interaction counts (from home, desktop)

| Goal | Path | Interactions | Verdict |
|---|---|---|---|
| Who is this / what role | Read hero | 0, but the name isn't in the H1 and is hidden on phones | Weak |
| Contact | "Let's talk" → contact section → Email | 2 | OK on desktop; on phones the button is hidden (footer only, after ~14,000 px) |
| Resume PDF | Quick Peek → paste JD or "Use a sample" → generate → Download | 4 + typing | Fails the 1–3 heuristic; requires a JD |
| Most complex engineering project | Work → scan 20 → open | 2 + scanning | No signal of which is most complex |
| Research interests | Research → scan 21 (mostly coursework) | 1 + scanning | No research-interest statement anywhere |
| Measurable business impact | Work → open cases | 2 per case | No roll-up of impact |
| How the disciplines connect | None | — | Not addressed explicitly |

## Problems

1. **The split is by provenance (academic vs professional), not by what visitors look for.** An engineering manager wants "most technical"; an operations leader wants "biggest impact"; a professor wants "research questions". The academic/professional split serves none directly and creates a forced first choice (Hick's law).
2. **"Work" is ambiguous**: it's the professional list in the nav, but the home "Selected work" mixes both tracks.
3. **No resume entry point** with a conventional label (Jakob's law: visitors expect "Resume" or "CV").
4. **No About page / identity narrative.** The multidisciplinary story (energy engineering → operations → data/AI → research) is implied by the hero sentence and the experience list but never stated.
5. **Activities is a top-level item with one entry.**
6. **No deep-link affordances in lists**: decision cards have anchors (good), but lists can't be filtered by URL.

## Proposed structure

```
Home  (/)
├── Hero: name (H1) · role line · one proof line · [Resume] [Contact]
├── Proof strip: 3–4 outcome stats (units deployed, buildings, % time saved, model size…)
├── Featured projects (4–6, mixed tracks, each with one metric)
├── How it connects: 3 short columns (Energy systems · Operations · Data & AI research)
├── Research snapshot (3–4 genuine research items + link)
└── Contact
├── Projects   (/projects/)   one index, filters: Track (Professional/Research/Coursework),
│                             Domain (Energy · Batteries · Thermostats · Buildings · Data & AI · Education),
│                             sort newest first; URL-addressable (?track=…&domain=…)
│   ├── Case study   (/professional/<slug>/)   unchanged URLs
│   └── Paper        (/academic/<slug>/)       unchanged URLs
├── Research   (/research/)   interests, questions, methods, capstone, papers/theses with artefacts;
│                             coursework linked as a filtered Projects view
├── Resume     (/resume/)     default: static PDF + HTML resume; secondary: "Tailor to a job description"
├── About      (/about/)      narrative, timeline (experience + education), activities, organisations
└── Contact    (/#contact or /contact/)
Footer: Projects · Research · Resume · About · Email · LinkedIn · GitHub (if any)
```

**Nav (5 items):** Projects · Research · Resume · About · Contact (as a button).
On < 560 px: brand + "Menu" disclosure button (native `<details>` or a button with `aria-expanded`) and a persistent "Contact".

**Why this shape**
- *Recognition over recall:* conventional labels (Projects, Resume, About).
- *Progressive disclosure:* home shows a sample of each kind of proof; indexes hold the rest.
- *Information scent:* each nav label says what is behind it.
- *Multidisciplinary without fragmentation:* one Projects index with filters lets every audience slice the same body of work; Research stays separate only for genuine research identity.
- *URL stability:* detail URLs stay as they are; `/academic/` and `/professional/` can redirect to `/projects/?track=…`.

**Alternatives considered**
- *Keep Research/Work split, add filters to each* — lower effort, keeps the forced choice. Reasonable interim step (Phase 2a).
- *Audience-based nav ("For recruiters", "For researchers")* — rejected: patronising, duplicates content, and visitors don't self-identify reliably.
- *Single long page* — rejected: already too long; hurts deep linking.

## Glossary

| Concept | Label to use | Don't use |
|---|---|---|
| All projects | Projects | Work (for the combined set) |
| Professional project detail | Case study | — |
| Academic project detail | Paper (if a paper/thesis) or Project | Publication (unless peer-reviewed) |
| Course assignments | Coursework | Research, publications |
| Capstone/theses/papers | Research | — |
| JD-tailored resume | Tailor to a job description (feature inside Resume) | Quick Peek as a nav label |
| Contact | Contact (nav), "Let's talk" (button copy OK) | — |
| Year on cards | Completion year | Start year |
