# scripts/

Run from the repository root.

| Script | Role |
|---|---|
| `freeze.py` | Exports the site to `build/` with Frozen-Flask: one `index.html` per page, static files, `404.html` and `.nojekyll`. Honours `FREEZER_BASE_URL` for sites under a path prefix. |
| `sync_notion.py` | Pulls project pages from Notion into `content/`. See below. |
| `build_index.py` | Stub for the future embedding index. Prints how many chunks would be indexed. |

## Syncing projects from Notion

Notion is the source of truth for projects: each child page of **Portfolio → Research Work**
becomes `content/academic/<slug>.md`, and each child of **Portfolio → Professional Projects**
becomes `content/professional/<slug>.md`.

**One-time setup**

1. Create an internal integration at <https://www.notion.so/profile/integrations>
   (read content is enough) and copy its secret.
2. In Notion, open the **Portfolio** page → `•••` → **Connections** → add the integration.
   Child pages inherit access.
3. Put the values in `.env` at the repository root (git-ignored, never commit it):

   ```
   NOTION_TOKEN=ntn_...
   NOTION_RESEARCH_PAGE_ID=<id of the Research Work page>
   NOTION_PROFESSIONAL_PAGE_ID=<id of the Professional Projects page>
   ```

   A page id is the 32 characters at the end of its URL. Never commit one, and don't
   publish these pages to the web. The published site is built by GitHub Actions, which reads
   the same values from repository secrets (see Deployment in the root README).

**Refreshing the live site.** It refreshes once a day. To do it now, use
**Actions → Publish → Run workflow** on GitHub.

**Previewing locally**

```bash
python scripts/sync_notion.py --dry-run
```

```bash
python scripts/sync_notion.py --prune
```

The synced files are git-ignored. The script validates every page with the site's own rules before writing anything, so a
mistake in Notion leaves `content/` untouched and names the page and field. Local files with
no Notion page are kept unless you pass `--prune`. `# TODO` comments at the top of existing
files are preserved.

**How pages map to fields.** Keep the template's headings: `## Summary`, `## Problem`,
`## Timeline`, `## Skills` and `## Authors` (comma-separated), `## Role`, `## Team`,
`## Organization`, `## Venue`, `## Links` (`**Label:** url` bullets), `## Decisions`
(`### question` followed by **ID / Options / Chose / Why / Card bubble** bullets, options as
nested bullets), `## Outcomes` (`**Metric:** value` bullets), `## Details` (becomes the page
body), and `## Site settings` (**Featured on homepage**, **Order**, **Hero effect**). The
quote line `slug <slug>` sets the file name; without it the title is slugified. Everything
from the first top-level `#` heading on (Role-targeted angles) is never synced, except `# Resume bullets`:
each bold role name there and the bullets under it become the project's `resume` field, which the
Quick Peek resume generator uses. `[placeholders]` and `⚠️` notes are dropped, and a role marked
"Not relevant" is left out. A bullet with a `[placeholder]` mid-sentence is skipped until you fill it in.

**Activities.** Set `NOTION_ACTIVITIES_PAGE_ID` to the Activities page. Each child page has
`## Summary`, `## Category`, `## Timeline`, `## Role`, `## Organization`, `## Links`,
`## Related project`, `## Highlights`, `## Details` and `## Site settings` (**Publish on site**,
**Order**). Only pages with Publish on site: Yes are written to `content/activities/`.
