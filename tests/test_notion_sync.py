"""The Notion sync turns a page written in the Notion template into a valid project file."""

from __future__ import annotations

import frontmatter
import pytest

from app.models import Project
from app.services.content import render_markdown
from scripts import sync_notion
from scripts.sync_notion import page_to_project, render_file


def text(content: str, bold: bool = False, href: str | None = None) -> dict:
    return {"plain_text": content, "href": href, "annotations": {"bold": bold}}


def block(kind: str, *parts: dict, children: list | None = None) -> dict:
    item = {"type": kind, kind: {"rich_text": list(parts)}}
    if children:
        item["_children"] = children
    return item


def h1(t: str) -> dict:
    return block("heading_1", text(t))


def h2(t: str) -> dict:
    return block("heading_2", text(t))


def h3(t: str) -> dict:
    return block("heading_3", text(t))


def para(t: str) -> dict:
    return block("paragraph", text(t))


def labelled(label: str, value: str = "", children: list | None = None, href: str | None = None) -> dict:
    return block("bulleted_list_item", text(f"{label}:", bold=True), text(f" {value}", href=href), children=children)


EMPTY = block("paragraph", {"plain_text": "No information on this section.", "href": None,
                            "annotations": {"italic": True}})

PAGE = [
    block("quote", text("Source file: content/professional/fleet-tool.md · slug fleet-tool · type professional")),
    h2("Summary (shown as Abstract)"), para("Built a fleet tool."),
    h2("Problem"), para("Fleets were hard to run."),
    h2("Timeline"), para("2025-01 to 2025-06"),
    h2("Skills"), para("Python, SQL, Data Quality"),
    h2("Role"), para("Engineer"),
    h2("Team"), EMPTY,
    h2("Venue"), block("paragraph", text("No information on this section. Ask the advisor.")),
    h2("Organization"), para("Example Co"),
    h2("Links"), labelled("Write-up", "blog post", href="https://example.com/post"),
    h2("Decisions"),
    h3("Where should checks run?"),
    labelled("ID", "gate-early"),
    labelled("Options", children=[block("bulleted_list_item", text("At the end")),
                                  block("bulleted_list_item", text("At ingest"))]),
    labelled("Chose", "At ingest"),
    labelled("Why", "Bad rows: caught before they spread."),
    block("bulleted_list_item", text("Card bubble:", bold=True), text(" "), *EMPTY["paragraph"]["rich_text"]),
    h2("Outcomes"), labelled("Hours saved", "40/month"),
    h2("Details"), h3("Scope"),
    block("bulleted_list_item", text("Ingest")), block("bulleted_list_item", text("Reports")),
    para("Shipped in June."),
    para("⚠️ Check with the client before publishing."),
    h2("Site settings"),
    labelled("Featured on homepage", "Yes"), labelled("Order", "100 (default)"), labelled("Hero effect", "none"),
    block("divider"),
    h1("Role-targeted angles"), h2("Energy Engineer"), para("Private: must not be synced."),
]


def test_page_maps_to_frontmatter() -> None:
    slug, data, body = page_to_project("Fleet tool", PAGE)
    assert slug == "fleet-tool"
    assert data == {
        "title": "Fleet tool",
        "summary": "Built a fleet tool.",
        "problem": "Fleets were hard to run.",
        "timeline": "2025-01 to 2025-06",
        "skills": ["Python", "SQL", "Data Quality"],
        "role": "Engineer",
        "org": "Example Co",
        "links": {"Write-up": "https://example.com/post"},
        "decisions": [{
            "id": "gate-early",
            "question": "Where should checks run?",
            "options": ["At the end", "At ingest"],
            "chose": "At ingest",
            "why": "Bad rows: caught before they spread.",
        }],
        "outcomes": [{"metric": "Hours saved", "value": "40/month"}],
        "featured": True,
    }
    assert "Private" not in body and "Role-targeted" not in body and "⚠️" not in body


def test_details_become_valid_markdown_and_file_validates() -> None:
    slug, data, body = page_to_project("Fleet tool", PAGE)
    assert body == "## Scope\n\n- Ingest\n- Reports\n\nShipped in June.\n"
    assert "<li>Reports</li>" in render_markdown(body)

    post = frontmatter.loads(render_file(data, body, ["# TODO: keep me"]))
    project = Project.model_validate({**post.metadata, "slug": slug, "type": "professional"})
    assert project.decisions[0].chose == "At ingest"


def test_label_split_uses_the_bold_prefix() -> None:
    from scripts.sync_notion import split_label

    assert split_label([text("Demo:", bold=True), text(" https://x.dev/a", href="https://x.dev/a")]) == (
        "Demo", "https://x.dev/a", "https://x.dev/a")
    assert split_label([text("Start time:", bold=True), text(" 09:30")])[:2] == ("Start time", "09:30")


def test_table_only_details_and_nested_notes() -> None:
    cell = lambda t: [text(t)]  # noqa: E731
    table = {"type": "table", "table": {}, "_children": [
        {"type": "table_row", "table_row": {"cells": [cell("Metric"), cell("Value")]}},
        {"type": "table_row", "table_row": {"cells": [cell("Comfort"), cell("94%")]}},
    ]}
    nested_note = block("bulleted_list_item", text("Shipped"),
                        children=[block("bulleted_list_item", text("⚠️ confirm the date"))])
    page = [h2("Summary"), para("S"), h2("Details"), table, nested_note]
    _, _, body = page_to_project("T", page)
    assert body == "| Metric | Value |\n| --- | --- |\n| Comfort | 94% |\n\n- Shipped\n"


def test_resume_bullets_section_is_parsed() -> None:
    from scripts.sync_notion import parse_resume, synced_blocks

    italic = {"plain_text": "Ordered by relevance.", "href": None, "annotations": {"italic": True}}
    blocks = [
        h2("Summary"), para("Built a fleet tool."),
        h1("Role-targeted angles"), h2("Energy Engineer"), block("bulleted_list_item", text("Angle only")),
        h1("Resume bullets"),
        block("paragraph", italic),
        block("paragraph", text("Energy Engineer", bold=True)),
        block("bulleted_list_item", text("Cut install time 30%. [Add measured figures, if available.]")),
        block("bulleted_list_item", text("Ran audits. ⚠️ check the number")),
        block("paragraph", text("Product Manager", bold=True), text(" Not relavent to this job")),
        block("bulleted_list_item", text("Should be skipped")),
    ]
    assert parse_resume(blocks) == {"Energy Engineer": ["Cut install time 30%.", "Ran audits."]}
    kept = synced_blocks(blocks)
    assert all(plain_text(b) != "Angle only" for b in kept)
    assert any(plain_text(b) == "Should be skipped" for b in kept)


def plain_text(item: dict) -> str:
    return "".join(part["plain_text"] for part in item[item["type"]]["rich_text"])


def test_inline_placeholder_drops_bullet() -> None:
    from scripts.sync_notion import clean_bullet

    assert clean_bullet("Led 50+ volunteers as [Head / Co-Head] of the council.") == ""
    assert clean_bullet("Cut costs 30%. [Add figures.]") == "Cut costs 30%."


def test_activity_page_publish_flag() -> None:
    from scripts.sync_notion import page_to_activity

    def page(publish: str) -> list:
        return [
            block("quote", text("slug judging-x · type activity")),
            h2("Summary"), para("Judged a hackathon."),
            h2("Category"), para("judging"),
            h2("Timeline"), para("2025-03 to 2025-03"),
            h2("Organization"), para("Example Hacks"),
            h2("Related project"), EMPTY,
            h2("Highlights"), labelled("Teams evaluated", "12"),
            h2("Details"), EMPTY,
            h2("Site settings"), labelled("Publish on site", publish),
        ]

    slug, data, body = page_to_activity("Judging Example Hacks", page("Yes"))
    assert slug == "judging-x" and body == ""
    assert data == {
        "title": "Judging Example Hacks", "summary": "Judged a hackathon.", "category": "Judging",
        "timeline": "2025-03 to 2025-03", "org": "Example Hacks",
        "highlights": [{"metric": "Teams evaluated", "value": "12"}],
    }
    assert page_to_activity("Draft", page("No"))[1] is None


def test_private_note_among_decision_options_is_dropped() -> None:
    options = [block("bulleted_list_item", text("Keep")), block("bulleted_list_item", text("⚠️ ask first"))]
    decisions = sync_notion.parse_decisions([h3("Which one?"), labelled("Options", children=options)])
    assert decisions[0]["options"] == ["Keep"]


def test_page_ids_are_hidden_in_public_logs(monkeypatch: pytest.MonkeyPatch) -> None:
    message = f"Notion API 404 for /blocks/{'a1' * 16}/children: no block 12345678-1234-1234-1234-123456789abc"
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    assert sync_notion.log_safe(message) == message
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    assert sync_notion.log_safe(message) == "Notion API 404 for /blocks/<id>/children: no block <id>"


def test_public_log_names_a_bad_page_without_quoting_it(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    path = sync_notion.CONTENT_DIR / "professional" / "bad-page.md"
    with pytest.raises(SystemExit) as stopped:
        sync_notion.validate({path: "---\ntitle: Bad\nsummary: Secret wording\n---\n"})
    assert "bad-page.md" in str(stopped.value)
    assert "Secret wording" not in str(stopped.value)


class FakeNotion:
    """Stands in for the API: every parent page is empty."""

    def children(self, block_id: str) -> list:
        return []


def test_sync_stops_when_a_parent_has_no_pages(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in sync_notion.PARENTS.values():
        monkeypatch.setenv(name, "parent")
    with pytest.raises(SystemExit, match="No academic pages found"):
        sync_notion.fetch_all(FakeNotion())
