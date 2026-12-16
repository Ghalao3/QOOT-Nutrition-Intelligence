import os
import secrets
from pathlib import Path
from flask import Flask

from app.database.db import init_db
from app.database.auth import init_auth_db


def create_app():
    app = Flask(__name__)

    environment = (os.environ.get("QOOT_ENV") or os.environ.get("APP_ENV") or "development").lower()
    configured_secret = os.environ.get("QOOT_SECRET_KEY") or os.environ.get("NUTRIBOT_SECRET_KEY")
    if environment == "production" and not configured_secret:
        raise RuntimeError("QOOT_SECRET_KEY must be configured in production.")

    app.secret_key = configured_secret or secrets.token_hex(32)
    cookie_secure = os.environ.get("QOOT_COOKIE_SECURE", "").lower() in {"1", "true", "yes"}
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SECURE=cookie_secure,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=6 * 1024 * 1024,
    )

    database_path = Path(app.instance_path) / "nutribot.db"
    app.config["DATABASE"] = str(database_path)
    init_db(app.config["DATABASE"])
    app.config["AUTH_DATABASE"] = str(Path(app.instance_path) / "auth.db")
    init_auth_db(app.config["AUTH_DATABASE"])

    @app.before_request
    def reject_cross_site_mutations():
        # SameSite cookies are the primary browser control; Fetch Metadata and
        # Origin checks add defense-in-depth without changing same-origin flows.
        from flask import request, jsonify
        if request.method not in {"POST", "PUT", "PATCH", "DELETE"}:
            return None
        if request.headers.get("Sec-Fetch-Site", "").lower() == "cross-site":
            return jsonify({"error": "Cross-site request rejected."}), 403
        origin = request.headers.get("Origin")
        if origin:
            from urllib.parse import urlsplit
            parsed = urlsplit(origin)
            if parsed.scheme not in {"http", "https"} or parsed.netloc.lower() != request.host.lower():
                return jsonify({"error": "Cross-origin request rejected."}), 403
        return None

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(self), microphone=(self), geolocation=()")
        response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        # Inline scripts/styles currently exist in templates; this policy is
        # deliberately report-only until nonce/hash migration is tested.
        response.headers.setdefault(
            "Content-Security-Policy-Report-Only",
            "default-src 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'; "
            "form-action 'self'; img-src 'self' data: blob:; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com data:; "
            "script-src 'self' 'unsafe-inline'; connect-src 'self'"
        )
        if cookie_secure:
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000")
        return response

    from app.routes.main import main_bp
    app.register_blueprint(main_bp)
    return app
