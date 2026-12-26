"""Every page renders, unknown URLs are 404s, and AI routes follow their feature flags."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from app.config import CONTENT_DIR
from app.services.chunking import project_to_chunks
from app.services.content import ContentRepository

PROJECTS = ContentRepository(CONTENT_DIR).all()


@pytest.fixture(scope="module")
def app() -> Iterator[Flask]:
    """One app for the module: building it parses every project, and pages don't change it."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("ENABLE_CHAT", "false")
        patch.setenv("ENABLE_JD_MATCH", "false")
        yield create_app("testing")


@pytest.fixture()
def client(app: Flask) -> FlaskClient:
    return app.test_client()


def detail_url(project) -> str:
    return f"/{project.type}/{project.slug}/"


def test_home(client: FlaskClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    for anchor in ('id="work"', 'id="academic"', 'id="contact"'):
        assert anchor in html


def test_home_h1_is_the_name_with_resume_and_contact(client: FlaskClient, app: Flask) -> None:
    html = client.get("/").get_data(as_text=True)
    name = app.extensions["content"].site["name"]
    assert re.search(rf'<h1 id="hero-title" class="display hero__title">{re.escape(name)}</h1>', html)
    hero = html.split('class="hero"', 1)[1].split("</section>", 1)[0]
    assert 'href="/resume/"' in hero and 'href="#contact"' in hero


def test_home_academic_band_is_capped_and_honest(client: FlaskClient) -> None:
    html = client.get("/").get_data(as_text=True)
    band = html.split('id="academic"', 1)[1].split("</section>", 1)[0]
    assert band.count('class="publication ') <= 5
    assert "publications" not in band.lower().replace('class="publications"', "")
    assert "Academic Projects" in band


@pytest.mark.parametrize("path", ["/academic/", "/professional/"])
def test_list_pages(client: FlaskClient, path: str) -> None:
    assert client.get(path).status_code == 200


@pytest.mark.parametrize("project", PROJECTS, ids=detail_url)
def test_every_detail_page(client: FlaskClient, project) -> None:
    response = client.get(detail_url(project))
    assert response.status_code == 200
    assert project.title in response.get_data(as_text=True)


@pytest.mark.parametrize(
    "path",
    ["/does-not-exist/", "/research/", "/academic/no-such-project/", "/professional/no-such-project/"],
)
def test_unknown_urls_are_404(client: FlaskClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 404
    assert "This page isn" in response.get_data(as_text=True)


def test_project_under_the_wrong_type_is_404(client: FlaskClient) -> None:
    project = PROJECTS[0]
    other = "academic" if project.type == "professional" else "professional"
    assert client.get(f"/{other}/{project.slug}/").status_code == 404


@pytest.mark.parametrize(
    "path", ["/", "/academic/", "/professional/", "/about/", "/resume/", "/missing/", *map(detail_url, PROJECTS)]
)
def test_exactly_one_h1(client: FlaskClient, path: str) -> None:
    html = client.get(path).get_data(as_text=True)
    assert len(re.findall(r"<h1[\s>]", html)) == 1


@pytest.mark.parametrize("project", PROJECTS, ids=detail_url)
def test_chunk_anchors_exist_on_detail_page(client: FlaskClient, project) -> None:
    """The chatbot will cite chunk anchors; each must be an element id on the page."""
    html = client.get(detail_url(project)).get_data(as_text=True)
    for chunk in project_to_chunks(project):
        assert f'id="{chunk.anchor}"' in html, f"missing #{chunk.anchor} for {chunk.id}"


def test_ai_routes_absent_by_default(client: FlaskClient) -> None:
    assert client.post("/api/chat").status_code == 404
    assert client.post("/api/jd-match").status_code == 404
    assert "chat-widget" not in client.get("/").get_data(as_text=True)


def test_ai_routes_follow_their_own_flags(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENABLE_CHAT", "true")
    monkeypatch.setenv("ENABLE_JD_MATCH", "false")
    client = create_app("testing").test_client()

    response = client.post("/api/chat", json={"question": "hi"})
    assert response.status_code == 501
    assert response.get_json() == {"error": "not_implemented", "feature": "chat"}
    assert client.post("/api/jd-match").status_code == 404
    assert "chat-widget" in client.get("/").get_data(as_text=True)


def test_home_welcome_dialog(client: FlaskClient, app: Flask) -> None:
    """Closed in the HTML (welcome.js opens it on a first visit), labelled by the name,
    and first in <body> so focus returns to the top of the page when it closes."""
    html = client.get("/").get_data(as_text=True)
    name = app.extensions["content"].site["name"]
    assert html.count("<dialog") == 1 and "<dialog class=\"welcome\" id=\"welcome\" open" not in html
    assert re.search(rf'<h2 id="welcome-title" class="welcome__title">{re.escape(name)}</h2>', html)
    body = html.split("<body>", 1)[1]
    assert body.index("<dialog") < body.index('class="skip-link"')
    assert 'value="one-page"' in html and 'value="elaborate"' in html and "js/welcome.js" in html


@pytest.mark.parametrize("path", ["/academic/", "/professional/", "/about/", "/resume/"])
def test_welcome_dialog_only_on_home(client: FlaskClient, path: str) -> None:
    assert "<dialog" not in client.get(path).get_data(as_text=True)


def test_resume_page_embeds_bullets_and_links(client: FlaskClient) -> None:
    response = client.get("/resume/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    match = re.search(r'<script type="application/json" id="resume-data">(.*?)</script>', html, re.S)
    assert match, "resume data missing"
    data = json.loads(match.group(1))
    assert len(data["projects"]) == len(PROJECTS)
    assert data["config"]["roles"], "resume.roles missing from site.yaml"
    for record in data["projects"]:
        assert client.get(record["url"]).status_code == 200
        assert {"start", "end", "bullets", "org", "role"} <= record.keys()


def test_activities_redirects_to_about(client: FlaskClient) -> None:
    response = client.get("/activities/")
    assert response.status_code == 301
    assert response.headers["Location"].endswith("/about/#activities")


def test_about_page(client: FlaskClient) -> None:
    response = client.get("/about/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    for anchor in ('id="services"', 'id="experience"', 'id="education"', 'id="activities"'):
        assert anchor in html
    content = ContentRepository(CONTENT_DIR)
    for activity in content.activities():
        assert f'id="{activity.slug}"' in html
        if activity.related:
            assert f'href="/{activity.related}/"' in html


@pytest.mark.parametrize("path", ["/academic/", "/professional/", "/about/", "/resume/", "/missing-page/"])
def test_top_level_pages_link_home(client: FlaskClient, path: str) -> None:
    html = client.get(path).get_data(as_text=True)
    assert re.search(r'<a class="back-link" href="/"><i class="ti ti-arrow-left" aria-hidden="true"></i>Home</a>', html)


def test_home_stats_fill_counts(client: FlaskClient) -> None:
    html = client.get("/").get_data(as_text=True)
    assert 'class="stats"' in html
    assert "{academic}" not in html
    academic = len([p for p in PROJECTS if p.type == "academic"])
    assert f'<dd class="stat__value">{academic}</dd>' in html


def test_nav_labels(client: FlaskClient) -> None:
    html = client.get("/").get_data(as_text=True)
    nav = html.split('aria-label="Main"', 1)[1].split("</nav>", 1)[0]
    for label, href in (
        ("Academic Projects", "/academic/"),
        ("Professional Projects", "/professional/"),
        ("Resume", "/resume/"),
        ("About", "/about/"),
    ):
        assert re.search(rf'href="{href}"[^>]*>{label}</a>', nav), label
    assert "Quick Peek" not in html and "recruiter" not in html


@pytest.mark.parametrize("kind", ["academic", "professional"])
def test_list_pages_are_newest_first(client: FlaskClient, kind: str) -> None:
    html = client.get(f"/{kind}/").get_data(as_text=True)
    years = [int(y) for y in re.findall(r'class="project-card__eyebrow">.*?· (\d{4})</p>', html)]
    assert years and years == sorted(years, reverse=True)


def test_list_heading_is_academic_projects(client: FlaskClient) -> None:
    html = client.get("/academic/").get_data(as_text=True)
    assert re.search(r'<h1 class="display page-title"[^>]*>Academic Projects</h1>', html)


def test_no_decorative_chart_on_paper_pages(client: FlaskClient) -> None:
    for project in (p for p in PROJECTS if p.type == "academic"):
        assert "teaser__bar" not in client.get(detail_url(project)).get_data(as_text=True)


def test_resume_has_default_role(app: Flask) -> None:
    config = app.extensions["content"].site["resume"]
    assert config["default_role"] in config["roles"]
