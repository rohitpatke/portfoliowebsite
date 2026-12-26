from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from flask import Flask, render_template, url_for

from .config import get_config
from .services.content import ContentRepository


def create_app(env: str | None = None) -> Flask:
    """Build the app for ``env`` (default: $APP_ENV). Malformed content stops startup."""
    load_dotenv()
    app = Flask(__name__)
    app.config.from_mapping(get_config(env or os.getenv("APP_ENV", "development")))

    content = ContentRepository(Path(app.config["CONTENT_DIR"]))
    app.extensions["content"] = content

    features = {"chat": app.config["ENABLE_CHAT"], "jd_match": app.config["ENABLE_JD_MATCH"]}

    photo = content.site.get("photo")
    has_photo = bool(photo) and (Path(app.static_folder) / photo).is_file()

    @app.template_filter("month")
    def month(value: str) -> str:
        """'2024-10' -> 'Oct 2024': spelled-out months read the same in every locale."""
        year, _, number = str(value).partition("-")
        names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
        return f"{names[int(number) - 1]} {year}" if number.isdigit() and 1 <= int(number) <= 12 else str(value)

    @app.template_filter("timeline")
    def timeline(value: str) -> str:
        """'2024-01 to 2026-07' -> 'Jan 2024 – Jul 2026'."""
        start, _, end = str(value).partition(" to ")
        return month(start) if not end or start == end else f"{month(start)} – {month(end)}"

    @app.context_processor
    def inject_globals() -> dict[str, Any]:
        # site_photo is None until the file exists; templates then show the initials.
        return {
            "site": content.site,
            "features": features,
            "site_photo": url_for("static", filename=photo) if has_photo else None,
            "site_url": app.config.get("SITE_URL", ""),
        }

    from .blueprints.main import bp as main_bp
    from .blueprints.projects import bp as projects_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(projects_bp)

    if features["chat"] or features["jd_match"]:
        from .ai import bp as ai_bp

        app.register_blueprint(ai_bp)

    @app.errorhandler(404)
    def not_found(_error: Exception) -> tuple[str, int]:
        return render_template("main/404.html"), 404

    return app
