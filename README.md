# Portfolio

A Flask + Jinja portfolio that separates **research** from **professional** work and shows,
for every project, the problem, the decisions and the outcomes. It runs live under gunicorn
or exports to static HTML for free hosting.

> This repository holds code only. Project and activity pages are pulled from a private
> Notion workspace at build time and are never committed.

## Quick start

Requires Python 3.11+. No Node.js, no build step.

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

```bash
cp .env.example .env
```

```bash
python scripts/sync_notion.py
```

```bash
python run.py
```

Open <http://127.0.0.1:5000>. Content is loaded once at startup: the dev server restarts when
you edit a file under `content/`, but restart it yourself after adding a new one.

## Where things are

Each folder has its own `README.md` with the details.

| Folder | What it holds |
|---|---|
| [`content/`](content/README.md) | All site text: `site.yaml` and one Markdown file per project |
| [`app/`](app/README.md) | The Flask app: factory, config, models |
| [`app/services/`](app/services/README.md) | Content loading, chunking, retrieval (no HTTP) |
| [`app/blueprints/`](app/blueprints/README.md) | Page routes |
| [`app/ai/`](app/ai/README.md) | Future AI endpoints and the plan for building them |
| [`app/templates/`](app/templates/README.md) | Jinja pages, sections and macros |
| [`app/static/`](app/static/README.md) | CSS, JS, images; design tokens and motion |
| [`scripts/`](scripts/README.md) | Notion sync, static export and the embedding-index stub |
| [`tests/`](tests/README.md) | pytest suite |

## Adding a project

Add `content/academic/<slug>.md` or `content/professional/<slug>.md`. The folder sets the
type and the file name becomes the URL (`/professional/<slug>/`). The full field reference
is in [`content/README.md`](content/README.md); a malformed file stops startup with a clear
error.

## Syncing from Notion

Projects are written in Notion and pulled into `content/` with:

```bash
python scripts/sync_notion.py --prune
```

Put `NOTION_TOKEN` and the parent page ids in `.env` (git-ignored). Setup steps are in
[`scripts/README.md`](scripts/README.md).

## Deployment

**GitHub Pages (used by this site).** `.github/workflows/publish.yml` syncs from Notion, runs
the tests, builds the static site and publishes it: once a day, on every push to `main`, and
when you press **Actions → Publish → Run workflow**. If any step fails, the previous version
stays live. Set it up once:

1. **Settings → Pages**: set **Source** to **GitHub Actions**, set the custom domain and
   turn on **Enforce HTTPS**.
2. **Settings → Secrets and variables → Actions**: add `NOTION_TOKEN`,
   `NOTION_RESEARCH_PAGE_ID`, `NOTION_PROFESSIONAL_PAGE_ID` and `NOTION_ACTIVITIES_PAGE_ID`.

Things to know:

- Whatever a Notion page says above its first `#` heading is published without review.
  Start a block with `⚠️` to keep it private.
- Keep the Notion pages unshared. The sync reads them through the integration token.
- The logs are public, so they name a failing page without quoting it. Run the sync or
  `pytest` locally to see why it failed.
- GitHub turns scheduled workflows off after 60 days without repository activity. Turn it
  back on in the **Actions** tab.

**Other static hosts.** The resume page works because matching and the PDF run in the
browser. Sync, then `python scripts/freeze.py`, and upload `build/`. For a site under a
path prefix, set the prefix when freezing:

```bash
FREEZER_BASE_URL=https://you.github.io/portfolio/ python scripts/freeze.py
```

**Live (needed for the AI features).** Set `SECRET_KEY` and any feature flags as environment
variables on the host (Render, Railway, Fly.io, ...) and start with:

```bash
gunicorn "app:create_app('production')" --bind 0.0.0.0:$PORT --workers 2
```

## Tests

The content tests need synced pages, so run the sync first on a fresh clone.

```bash
pytest
```

## What to replace

- [ ] `content/site.yaml`: name, contact details, hero pieces, services, experience, skill aliases.
- [ ] Your own Notion pages for projects and activities (see `scripts/README.md`).
- [ ] `SAMPLE_JD` in `app/static/js/lib/jd-store.js`: a job description that fits your skills.
- [ ] `app/static/img/profile.jpg`: square photo for the nav and social previews (initials show until it exists).
- [ ] `resume` in `content/site.yaml`: summary, positions, education, `default_role` and role keywords for the resume page.
- [ ] `app/static/img/favicon.svg` (optional).
- [ ] Version pins in `requirements.txt` and the Tabler Icons / Google Fonts links in
      `app/templates/base.html`. Upgrade deliberately and rerun `pytest`.
