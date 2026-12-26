# tests/

Run with `pytest` from the repository root.

| File | Checks |
|---|---|
| `test_content.py` | Every project file validates, both tracks have projects, `skill_aliases` keys are real skills, chunk ids are unique, and malformed files fail loudly |
| `test_notion_sync.py` | A page in the Notion template becomes a valid project file; angles and resume bullets are never synced |
| `test_routes.py` | All pages return 200, unknown URLs and wrong types return 404, one `<h1>` per page, chunk anchors exist on detail pages, resume data is embedded, nav labels, newest-first lists, no homepage modal, `/activities/` redirect, AI routes follow their flags |
