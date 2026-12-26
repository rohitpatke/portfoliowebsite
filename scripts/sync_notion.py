"""Pull project pages from Notion into content/academic/ and content/professional/.

Each child page of the Research and Professional parent pages becomes one Markdown file.
Pages follow the template in Notion: `## Summary`, `## Problem`, ... `## Site settings`.
Everything from the first `# ` heading on is skipped, except the `# Resume bullets` section,
which becomes the `resume` field ({target role: [bullets]}) used by the resume generator.

Child pages of the Activities parent (optional, NOTION_ACTIVITIES_PAGE_ID) become
content/activities/<slug>.md; only pages whose **Publish on site** setting is Yes are written.

Usage:
    python scripts/sync_notion.py            # validate, then write files
    python scripts/sync_notion.py --dry-run  # show what would change
    python scripts/sync_notion.py --prune    # also delete local files with no Notion page

Needs NOTION_TOKEN, NOTION_RESEARCH_PAGE_ID and NOTION_PROFESSIONAL_PAGE_ID (see .env.example);
NOTION_ACTIVITIES_PAGE_ID is optional.
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import re
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import yaml  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

from app.config import CONTENT_DIR  # noqa: E402
from app.models import ACTIVITY_CATEGORIES  # noqa: E402
from app.services.content import (  # noqa: E402
    ACTIVITIES_DIR, ContentError, ContentRepository, load_activity, load_project,
)

API = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"
EMPTY = "No information on this section."
WORKERS = 4  # pages fetched in parallel; Notion allows about 3 requests a second on average
NOTE_PREFIX = "⚠️"  # a block starting with this is a private note and is never synced
PARENTS = {"academic": "NOTION_RESEARCH_PAGE_ID", "professional": "NOTION_PROFESSIONAL_PAGE_ID"}
FIELD_ORDER = (
    "title", "summary", "problem", "timeline", "skills", "role", "team", "org", "venue",
    "authors", "links", "decisions", "outcomes", "resume", "featured", "order", "hero_effect",
)
RESUME_HEADING = "resume bullets"
ACTIVITIES_ENV = "NOTION_ACTIVITIES_PAGE_ID"
ACTIVITY_FIELD_ORDER = (
    "title", "summary", "category", "timeline", "role", "org", "links", "related", "highlights", "order",
)

PAGE_ID = re.compile(r"[0-9a-f]{32}|[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", re.I)

Block = dict[str, Any]


def public_log() -> bool:
    """GitHub Actions logs of a public repository can be read by anyone."""
    return bool(os.getenv("GITHUB_ACTIONS"))


def log_safe(message: str) -> str:
    """Hide Notion page ids when the message goes to a public log."""
    return PAGE_ID.sub("<id>", message) if public_log() else message


# ---------- Notion API ----------

class Notion:
    def __init__(self, token: str) -> None:
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": NOTION_VERSION,
        }

    def _get(self, path: str) -> dict[str, Any]:
        request = urllib.request.Request(f"{API}{path}", headers=self.headers)
        for attempt in range(5):
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    return json.load(response)
            except urllib.error.HTTPError as error:
                if error.code == 429 and attempt < 4:
                    time.sleep(float(error.headers.get("Retry-After", 1)))
                    continue
                detail = error.read().decode(errors="replace")
                raise SystemExit(log_safe(f"Notion API {error.code} for {path}: {detail}")) from None
        raise SystemExit(log_safe(f"Notion API kept rate-limiting {path}"))

    def children(self, block_id: str) -> list[Block]:
        blocks: list[Block] = []
        cursor = ""
        while True:
            page = self._get(f"/blocks/{block_id}/children?page_size=100{cursor}")
            blocks += page["results"]
            if not page.get("has_more"):
                return blocks
            cursor = f"&start_cursor={page['next_cursor']}"

    def tree(self, block_id: str, top_level: bool = False) -> list[Block]:
        """Children with nested children under ``_children``.

        On a project page (``top_level``) everything from the first `# ` heading on is never
        synced except the `# Resume bullets` section, so other nested blocks are not fetched.
        """
        blocks = self.children(block_id)
        if top_level:
            blocks = synced_blocks(blocks)
        for block in blocks:
            if block.get("has_children") and block["type"] != "child_page":
                block["_children"] = self.tree(block["id"])
        return blocks


def synced_blocks(blocks: list[Block]) -> list[Block]:
    """Blocks before the first `# ` heading, plus the `# Resume bullets` section."""
    kept: list[Block] = []
    keep = True
    for block in blocks:
        if block["type"] == "heading_1":
            keep = plain(rich(block)).lower() == RESUME_HEADING
        if keep:
            kept.append(block)
    return kept


# ---------- Rich text ----------

def rich(block: Block) -> list[dict[str, Any]]:
    return block.get(block["type"], {}).get("rich_text", [])


def plain(rich_text: list[dict[str, Any]]) -> str:
    return "".join(part["plain_text"] for part in rich_text).strip()


def markdown(rich_text: list[dict[str, Any]]) -> str:
    out = []
    for part in rich_text:
        text = part["plain_text"]
        notes = part.get("annotations", {})
        if not text.strip():
            out.append(text)
            continue
        lead, core, trail = re.match(r"^(\s*)(.*?)(\s*)$", text, re.S).groups()
        if notes.get("code"):
            core = f"`{core}`"
        if notes.get("bold"):
            core = f"**{core}**"
        if notes.get("italic"):
            core = f"*{core}*"
        if notes.get("strikethrough"):
            core = f"~~{core}~~"
        if part.get("href"):
            core = f"[{core}]({part['href']})"
        out.append(f"{lead}{core}{trail}")
    return "".join(out)


def split_label(rich_text: list[dict[str, Any]]) -> tuple[str, str, str | None]:
    """'**Label:** value' -> (label, value, first link in the value).

    The bold prefix is the label, so a value may contain colons (times, URLs). Without a bold
    prefix the text is split at its first colon.
    """
    bold = list(itertools.takewhile(lambda part: part.get("annotations", {}).get("bold"), rich_text))
    if bold and plain(bold).endswith(":"):
        label, value = plain(bold)[:-1], plain(rich_text[len(bold):])
    else:
        label, _, value = plain(rich_text).partition(":")
    href = next((part["href"] for part in rich_text if part.get("href")), None)
    return label.strip(), value.strip(), href


# ---------- Blocks to Markdown (project body) ----------

LIST_KINDS = ("bulleted_list_item", "numbered_list_item", "to_do")


def blocks_to_markdown(blocks: list[Block], indent: str = "") -> str:
    """Convert a Notion block tree to Markdown. Headings become `##` (the page's h2 level)."""
    lines: list[str] = []
    number = 0
    previous = None
    for block in blocks:
        kind = block["type"]
        children = block.get("_children", [])
        text = markdown(rich(block))
        if plain(rich(block)).startswith(NOTE_PREFIX):
            continue
        if previous in LIST_KINDS and kind not in LIST_KINDS:
            lines.append("")
        number = number + 1 if kind == "numbered_list_item" else 0
        if kind.startswith("heading_"):
            lines += [f"## {text}", ""]
        elif kind == "paragraph":
            lines += [f"{indent}{text}", ""]
        elif kind in LIST_KINDS:
            marker = f"{number}." if kind == "numbered_list_item" else "-"
            lines.append(f"{indent}{marker} {text}")
            if children:
                lines.append(blocks_to_markdown(children, indent + "    ").strip("\n"))
        elif kind in ("quote", "callout"):
            lines += [f"{indent}> {text}", ""]
        elif kind == "code":
            language = block["code"].get("language", "")
            lines += [f"```{'' if language == 'plain text' else language}", plain(rich(block)), "```", ""]
        elif kind == "divider":
            lines += ["---", ""]
        elif kind == "table" and children:
            rows = [[markdown(cell).replace("|", "\\|") for cell in row["table_row"]["cells"]]
                    for row in children]
            lines.append("| " + " | ".join(rows[0]) + " |")
            lines.append("| " + " | ".join("---" for _ in rows[0]) + " |")
            lines += ["| " + " | ".join(row) + " |" for row in rows[1:]]
            lines.append("")
        elif kind == "image":
            image = block["image"]
            source = image.get("external", image.get("file", {})).get("url")
            if source:
                lines += [f"![{plain(image.get('caption', []))}]({source})", ""]
        else:
            print(f"  warning: skipped a Notion '{kind}' block (not supported)", file=sys.stderr)
        previous = kind
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip("\n") + "\n"


# ---------- Page to project ----------

def split_sections(blocks: list[Block]) -> tuple[str | None, dict[str, list[Block]]]:
    """Return (slug from the 'Source file' quote, {section name: blocks})."""
    slug = None
    sections: dict[str, list[Block]] = {}
    current: list[Block] | None = None
    for block in blocks:
        kind = block["type"]
        if kind == "heading_1":
            break
        if kind == "quote" and slug is None and (found := re.search(r"slug\s+([a-z0-9-]+)", plain(rich(block)))):
            slug = found.group(1)
            continue
        if kind == "heading_2":
            name = re.sub(r"\(.*?\)", "", plain(rich(block))).strip().lower()
            current = sections.setdefault(name, [])
            continue
        if current is not None and not plain(rich(block)).startswith(NOTE_PREFIX):
            current.append(block)
    for section in sections.values():
        while section and section[-1]["type"] == "divider":
            section.pop()
    return slug, sections


def section_text(blocks: list[Block]) -> str | None:
    """Joined text of a section; empty when it starts with the template's 'No information' line."""
    text = " ".join(plain(rich(b)) for b in blocks if plain(rich(b)))
    return None if not text or text.startswith(EMPTY) else text


def comma_list(blocks: list[Block]) -> list[str]:
    text = section_text(blocks)
    return [item.strip() for item in text.split(",") if item.strip()] if text else []


def parse_links(blocks: list[Block]) -> dict[str, str]:
    links = {}
    for block in blocks:
        if block["type"] != "bulleted_list_item":
            continue
        label, value, href = split_label(rich(block))
        if label and (href or value):
            links[label] = href or value
    return links


def parse_decisions(blocks: list[Block]) -> list[dict[str, Any]]:
    decisions: list[dict[str, Any]] = []
    for block in blocks:
        if block["type"] == "heading_3":
            decisions.append({"question": plain(rich(block))})
        elif block["type"] == "bulleted_list_item" and decisions:
            label, value, _ = split_label(rich(block))
            key = {"id": "id", "options": "options", "chose": "chose", "why": "why",
                   "card bubble": "bubble"}.get(label.lower())
            if key == "options":
                options = [plain(rich(c)) for c in block.get("_children", [])]
                decisions[-1]["options"] = [o for o in options if not o.startswith(NOTE_PREFIX)]
            elif key and value and not value.startswith(EMPTY):
                decisions[-1][key] = value
    order = ("id", "question", "options", "chose", "why", "bubble")
    return [{k: d[k] for k in order if k in d} for d in decisions]


def parse_outcomes(blocks: list[Block]) -> list[dict[str, str]]:
    outcomes = []
    for block in blocks:
        if block["type"] == "bulleted_list_item":
            metric, value, _ = split_label(rich(block))
            if metric and value:
                outcomes.append({"metric": metric, "value": value})
    return outcomes


def clean_bullet(text: str) -> str:
    """Drop trailing `[instructions]` and ⚠️ notes from a resume bullet.

    A bullet that still has a `[placeholder]` mid-sentence needs your input, so it is
    dropped (returns "") rather than published with a hole in it.
    """
    text = text.split(NOTE_PREFIX, 1)[0]
    text = re.sub(r"(\s*\\?\[[^\]]*\\?\]\s*)+$", "", text.strip())
    if "[" in text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def parse_resume(blocks: list[Block]) -> dict[str, list[str]]:
    """`# Resume bullets`: a bold role name on its own line, then that role's bullets.

    A role whose line says it is not relevant ("Not relevant to this job") is left out.
    """
    resume: dict[str, list[str]] = {}
    inside = False
    role: str | None = None
    for block in blocks:
        kind = block["type"]
        if kind == "heading_1":
            inside = plain(rich(block)).lower() == RESUME_HEADING
            role = None
            continue
        if not inside:
            continue
        parts = rich(block)
        if kind == "paragraph" and parts:
            bold = list(itertools.takewhile(lambda p: p.get("annotations", {}).get("bold"), parts))
            if not bold:
                continue  # the italic note under the heading
            name = plain(bold).rstrip(":").strip()
            rest = plain(parts[len(bold):]).lower()
            role = None if "not rel" in rest else name
        elif kind == "bulleted_list_item" and role:
            bullet = clean_bullet(plain(parts))
            if bullet and "not rel" not in bullet.lower():
                resume.setdefault(role, []).append(bullet)
    return resume


def parse_settings(blocks: list[Block]) -> dict[str, Any]:
    settings: dict[str, Any] = {}
    for block in blocks:
        label, value, _ = split_label(rich(block))
        label = label.lower()
        if label.startswith("featured"):
            settings["featured"] = value.lower().startswith("yes")
        elif label == "order" and (number := re.match(r"\d+", value)):
            settings["order"] = int(number.group())
        elif label == "hero effect" and value.lower() not in ("", "none"):
            settings["hero_effect"] = value.lower()
    return settings


def page_to_project(title: str, blocks: list[Block]) -> tuple[str | None, dict[str, Any], str]:
    """Return (slug, frontmatter, Markdown body) for one Notion project page."""
    slug, sections = split_sections(blocks)
    get = lambda name: sections.get(name, [])  # noqa: E731
    data: dict[str, Any] = {
        "title": title,
        "summary": section_text(get("summary")),
        "problem": section_text(get("problem")),
        "timeline": section_text(get("timeline")),
        "skills": comma_list(get("skills")),
        "role": section_text(get("role")),
        "team": section_text(get("team")),
        "org": section_text(get("organization")),
        "venue": section_text(get("venue")),
        "authors": comma_list(get("authors")),
        "links": parse_links(get("links")),
        "decisions": parse_decisions(get("decisions")),
        "outcomes": parse_outcomes(get("outcomes")),
        "resume": parse_resume(blocks),
        **parse_settings(get("site settings")),
    }
    if data.get("featured") is False:
        del data["featured"]
    if data.get("order") == 100:
        del data["order"]
    frontmatter = {key: data[key] for key in FIELD_ORDER if data.get(key) not in (None, [], {})}
    details = get("details")
    is_empty = not details or " ".join(plain(rich(b)) for b in details).strip().startswith(EMPTY)
    body = "" if is_empty else blocks_to_markdown(details)
    return slug, frontmatter, body


def page_to_activity(title: str, blocks: list[Block]) -> tuple[str | None, dict[str, Any] | None, str]:
    """Return (slug, frontmatter, body) for an Activities page; frontmatter is None when the
    page is not published (Publish on site: No)."""
    slug, sections = split_sections(blocks)
    get = lambda name: sections.get(name, [])  # noqa: E731
    publish = False
    order = None
    for block in get("site settings"):
        label, value, _ = split_label(rich(block))
        if label.lower().startswith("publish"):
            publish = value.lower().startswith("yes")
        elif label.lower() == "order" and (number := re.match(r"\d+", value)):
            order = int(number.group())
    if not publish:
        return slug, None, ""
    category = section_text(get("category"))
    canonical = {c.lower(): c for c in ACTIVITY_CATEGORIES}
    data: dict[str, Any] = {
        "title": title,
        "summary": section_text(get("summary")),
        "category": canonical.get((category or "").lower(), category),
        "timeline": section_text(get("timeline")),
        "role": section_text(get("role")),
        "org": section_text(get("organization")),
        "links": parse_links(get("links")),
        "related": section_text(get("related project")),
        "highlights": parse_outcomes(get("highlights")),
        "order": None if order == 100 else order,
    }
    frontmatter = {key: data[key] for key in ACTIVITY_FIELD_ORDER if data.get(key) not in (None, [], {})}
    details = get("details")
    is_empty = not details or " ".join(plain(rich(b)) for b in details).strip().startswith(EMPTY)
    return slug, frontmatter, "" if is_empty else blocks_to_markdown(details)


def slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


class _Dumper(yaml.SafeDumper):
    """Lists of short plain values on one line (`skills: [a, b]`), everything else (including
    resume bullets) in block style."""

    def represent_list(self, data: list[Any]) -> yaml.Node:
        flow = all(not isinstance(item, (dict, list)) and len(str(item)) <= 80 for item in data)
        return self.represent_sequence("tag:yaml.org,2002:seq", data, flow_style=flow)


_Dumper.add_representer(list, _Dumper.represent_list)


def render_file(frontmatter: dict[str, Any], body: str, comments: list[str]) -> str:
    dumped = yaml.dump(
        frontmatter, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10_000,
        default_flow_style=False,
    )
    header = "".join(f"{line}\n" for line in comments)
    return f"---\n{header}{dumped}---\n" + (f"\n{body}" if body.strip() else "")


def leading_comments(path: Path) -> list[str]:
    """Keep the `# TODO` notes at the top of an existing file's frontmatter."""
    if not path.is_file():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()[1:]
    return list(itertools.takewhile(lambda line: line.startswith("#"), lines))


# ---------- Main ----------

def fetch_activities(notion: Notion, files: dict[Path, str]) -> None:
    parent = os.getenv(ACTIVITIES_ENV)
    if not parent:
        print(f"activities: skipped ({ACTIVITIES_ENV} not set)")
        return
    pages = [b for b in notion.children(parent) if b["type"] == "child_page"]
    with ThreadPoolExecutor(WORKERS) as pool:
        trees = list(pool.map(lambda page: notion.tree(page["id"], top_level=True), pages))
    published = 0
    for page, blocks in zip(pages, trees):
        title = page["child_page"]["title"].strip()
        slug, frontmatter, body = page_to_activity(title, blocks)
        if frontmatter is None:
            continue
        published += 1
        path = CONTENT_DIR / ACTIVITIES_DIR / f"{slug or slugify(title)}.md"
        if path in files:
            raise SystemExit(f"Two Notion pages map to {path.name}; give one a different slug.")
        files[path] = render_file(frontmatter, body, leading_comments(path))
    print(f"activities: {len(pages)} pages, {published} published")


def fetch_all(notion: Notion) -> dict[Path, str]:
    files: dict[Path, str] = {}
    for kind, env_name in PARENTS.items():
        parent = os.getenv(env_name)
        if not parent:
            raise SystemExit(f"Set {env_name} in .env (see .env.example).")
        pages = [b for b in notion.children(parent) if b["type"] == "child_page"]
        print(f"{kind}: {len(pages)} pages")
        if not pages:
            raise SystemExit(f"No {kind} pages found; check {env_name} and the integration's access.")
        with ThreadPoolExecutor(WORKERS) as pool:
            trees = pool.map(lambda page: notion.tree(page["id"], top_level=True), pages)
        for page, blocks in zip(pages, trees):
            title = page["child_page"]["title"].strip()
            slug, frontmatter, body = page_to_project(title, blocks)
            path = CONTENT_DIR / kind / f"{slug or slugify(title)}.md"
            if path in files:
                raise SystemExit(f"Two Notion pages map to {path.name}; give one a different slug.")
            files[path] = render_file(frontmatter, body, leading_comments(path))
    fetch_activities(notion, files)
    return files


def validate(files: dict[Path, str]) -> None:
    """Check every generated file with the site's own rules before touching content/."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        shutil.copy(CONTENT_DIR / "site.yaml", tmp_dir / "site.yaml")
        for kind in (*PARENTS, ACTIVITIES_DIR):
            (tmp_dir / kind).mkdir()
        errors = []
        for path, text in files.items():
            target = tmp_dir / path.parent.name / path.name
            target.write_text(text, encoding="utf-8")
            try:
                (load_activity if path.parent.name == ACTIVITIES_DIR else load_project)(target)
            except ContentError as error:
                errors.append(str(error).replace(str(tmp_dir), "content"))
        if not errors:
            try:
                ContentRepository(tmp_dir)
            except ContentError as error:
                errors.append(str(error).replace(str(tmp_dir), "content"))
        if errors:
            if public_log():  # the details quote page text, so name the files only
                errors = [error.split(": ", 1)[0] for error in errors]
                errors.append("Run `python scripts/sync_notion.py --dry-run` locally to see why.")
            raise SystemExit("Not written: Notion pages need fixing.\n\n" + "\n\n".join(errors))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="show changes without writing")
    parser.add_argument("--prune", action="store_true", help="delete local files with no Notion page")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    token = os.getenv("NOTION_TOKEN")
    if not token:
        raise SystemExit("Set NOTION_TOKEN in .env (see .env.example).")

    files = fetch_all(Notion(token))
    validate(files)

    folders = [*PARENTS, *([ACTIVITIES_DIR] if os.getenv(ACTIVITIES_ENV) else [])]
    local = {p for kind in folders for p in (CONTENT_DIR / kind).glob("*.md")}
    for path, text in sorted(files.items()):
        old = path.read_text(encoding="utf-8") if path.is_file() else None
        if old == text:
            continue
        print(f"{'add' if old is None else 'update'}: {path.relative_to(ROOT)}")
        if not args.dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)  # content folders are not in git
            path.write_text(text, encoding="utf-8")
    for path in sorted(local - files.keys()):
        print(f"{'delete' if args.prune else 'not in Notion (kept)'}: {path.relative_to(ROOT)}")
        if args.prune and not args.dry_run:
            path.unlink()
    print("Dry run: nothing written." if args.dry_run else "Done. Restart the dev server to see changes.")


if __name__ == "__main__":
    main()
