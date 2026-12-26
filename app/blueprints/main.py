from __future__ import annotations

import re

from flask import Blueprint, redirect, render_template, url_for

from ..models import Project
from ..services.content import get_content

bp = Blueprint("main", __name__)


def project_url(project: Project) -> str:
    return url_for("projects.detail", kind=project.type, slug=project.slug)


def home_stats() -> list[dict[str, str]]:
    """site.yaml `stats` with {academic}, {professional}, {projects}, {activities} filled in."""
    content = get_content()
    counts = {
        "academic": len(content.by_type("academic")),
        "professional": len(content.by_type("professional")),
        "projects": len(content.all()),
        "activities": len(content.activities()),
    }
    fill = lambda text: re.sub(r"\{(\w+)\}", lambda m: str(counts.get(m.group(1), m.group(0))), str(text))  # noqa: E731
    return [{key: fill(value) for key, value in stat.items()} for stat in content.site.get("stats", [])]


HOME_ACADEMIC_LIMIT = 5


@bp.get("/")
def index() -> str:
    content = get_content()
    academic = content.newest("academic")
    return render_template(
        "main/index.html",
        featured=content.featured(),
        academic=academic[:HOME_ACADEMIC_LIMIT],
        academic_total=len(academic),
        stats=home_stats(),
    )


@bp.get("/about/")
def about() -> str:
    content = get_content()
    related = {
        a.slug: content.get(*a.related.split("/")) for a in content.activities() if a.related
    }
    return render_template(
        "main/about.html", groups=content.activities_by_category(), related=related
    )


@bp.get("/resume/")
def resume() -> str:
    """Quick Peek: a resume tailored in the browser to a pasted job description."""
    content = get_content()
    return render_template(
        "main/resume.html",
        resume_data={
            "projects": content.resume_records(project_url),
            "config": content.site.get("resume", {}),
            "activities": [
                {
                    "title": a.title,
                    "category": a.category,
                    "role": a.role,
                    "org": a.org,
                    "summary": a.summary,
                    "start": a.start,
                    "end": a.ends,
                    "url": url_for("main.about", _anchor=a.slug),
                }
                for a in content.activities()
            ],
        },
    )


@bp.get("/activities/")
def activities():
    """Activities moved into About; keep old links working."""
    return redirect(url_for("main.about", _anchor="activities"), code=301)
