"""ContentRepository: the only code that reads ``content/``, once at startup."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import frontmatter
import markdown
import yaml
from flask import current_app
from pydantic import ValidationError

from ..models import ACTIVITY_CATEGORIES, COMPUTED_FIELDS, PROJECT_TYPES, Activity, Project

ACTIVITIES_DIR = "activities"

MARKDOWN_EXTENSIONS = ["extra", "sane_lists"]
SITE_REQUIRED_KEYS = (
    "name", "initials", "tagline", "headline", "status", "email", "linkedin",
    "hero", "services", "experience", "organizations", "skill_aliases",
)


class ContentError(RuntimeError):
    """A content file is missing or invalid."""


def render_markdown(text: str) -> str:
    return markdown.markdown(text, extensions=MARKDOWN_EXTENSIONS, output_format="html")


def load_project(path: Path) -> Project:
    return _load(path, Project, {"type": path.parent.name})


def load_activity(path: Path) -> Activity:
    return _load(path, Activity, {})


def _load(path: Path, model: type[Project] | type[Activity], extra: dict[str, Any]) -> Any:
    try:
        post = frontmatter.load(path)
    except (yaml.YAMLError, UnicodeDecodeError) as error:
        raise ContentError(f"{path}: could not parse frontmatter: {error}") from error

    clashes = COMPUTED_FIELDS & post.metadata.keys()
    if clashes:
        raise ContentError(f"{path}: remove {', '.join(sorted(clashes))}; they are set automatically")

    data = {**post.metadata, "slug": path.stem, **extra, "body_html": render_markdown(post.content)}
    try:
        return model.model_validate(data)
    except ValidationError as error:
        raise ContentError(f"{path}: invalid {model.__name__.lower()}\n{error}") from error


def load_site(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ContentError(f"{path} not found")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ContentError(f"{path}: expected a mapping at the top level")
    missing = [key for key in SITE_REQUIRED_KEYS if key not in data]
    if missing:
        raise ContentError(f"{path}: missing keys: {', '.join(missing)}")
    aliases = data["skill_aliases"]
    if not isinstance(aliases, dict) or not all(isinstance(v, list) for v in aliases.values()):
        raise ContentError(f"{path}: skill_aliases must map each skill to a list of terms")
    resume = data.get("resume", {})
    if not isinstance(resume, dict) or not isinstance(resume.get("roles", {}), dict):
        raise ContentError(f"{path}: resume.roles must map each role to a list of terms")
    return data


class ContentRepository:
    def __init__(self, content_dir: Path) -> None:
        self.content_dir = content_dir
        self.site: dict[str, Any] = load_site(content_dir / "site.yaml")
        self._aliases = {
            skill.lower(): [str(term).lower() for term in terms]
            for skill, terms in self.site["skill_aliases"].items()
        }
        self._projects = self._load_projects()
        self._by_key = {(p.type, p.slug): p for p in self._projects}
        self._activities = self._load_activities()

    def _load_projects(self) -> list[Project]:
        projects = [
            load_project(path)
            for kind in PROJECT_TYPES
            for path in sorted((self.content_dir / kind).glob("*.md"))
        ]
        projects.sort(key=lambda p: p.ends, reverse=True)  # newest first...
        projects.sort(key=lambda p: p.order)  # ...within each `order` value (sort is stable)
        return projects

    def _load_activities(self) -> list[Activity]:
        folder = self.content_dir / ACTIVITIES_DIR
        activities = [load_activity(path) for path in sorted(folder.glob("*.md"))] if folder.is_dir() else []
        for activity in activities:
            if activity.related and tuple(activity.related.split("/")) not in self._by_key:
                raise ContentError(
                    f"{folder / activity.slug}.md: related project {activity.related!r} does not exist"
                )
        activities.sort(key=lambda a: a.ends, reverse=True)
        activities.sort(key=lambda a: a.order)
        return activities

    def activities(self) -> list[Activity]:
        return list(self._activities)

    def activities_by_category(self) -> list[tuple[str, list[Activity]]]:
        """Categories in their defined order, each with its activities; empty ones left out."""
        groups = [(c, [a for a in self._activities if a.category == c]) for c in ACTIVITY_CATEGORIES]
        return [(category, items) for category, items in groups if items]

    def all(self) -> list[Project]:
        return list(self._projects)

    def by_type(self, kind: str) -> list[Project]:
        return [p for p in self._projects if p.type == kind]

    def newest(self, kind: str) -> list[Project]:
        """One track, newest first by completion month, ignoring the curated `order`."""
        return sorted(self.by_type(kind), key=lambda p: (p.ends, p.timeline), reverse=True)

    def featured(self) -> list[Project]:
        return [p for p in self._projects if p.featured]

    def get(self, kind: str, slug: str) -> Project | None:
        return self._by_key.get((kind, slug))

    def skill_terms(self, skill: str) -> list[str]:
        terms = [skill.lower(), *self._aliases.get(skill.lower(), [])]
        return list(dict.fromkeys(terms))

    def match_records(self, url_for_project: Callable[[Project], str]) -> list[dict[str, Any]]:
        """Per-project matching data (skills with their alias terms) for Quick Peek."""
        return [
            {
                "title": project.title,
                "type": project.type,
                "label": project.type_label,
                "url": url_for_project(project),
                "evidence": project.summary,
                "year": project.year,
                "ends": project.ends,
                "skills": [
                    {"name": skill, "terms": self.skill_terms(skill)} for skill in project.skills
                ],
            }
            for project in self._projects
        ]

    def resume_records(self, url_for_project: Callable[[Project], str]) -> list[dict[str, Any]]:
        """Per-project data for the Quick Peek resume generator, embedded as JSON."""
        records = self.match_records(url_for_project)
        for record, project in zip(records, self._projects):
            start, end = project.timeline.split(" to ")
            record.update(
                slug=project.slug,
                org=project.org,
                venue=project.venue,
                role=project.role,
                start=start,
                end=end,
                outcomes=[outcome.model_dump() for outcome in project.outcomes],
                bullets=project.resume,
            )
        return records


def get_content() -> ContentRepository:
    return current_app.extensions["content"]
