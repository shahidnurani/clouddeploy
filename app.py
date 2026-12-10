"""CloudDeploy - AWS Scalable Web Application & Cloud Architecture Showcase."""

from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request, send_from_directory

from config import Config, get_runtime_info

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

ALLOWED_INQUIRY_TYPES = {
    "Academic Review",
    "AWS Architecture Inquiry",
    "Deployment Support",
    "General Feedback",
}

PROJECT_HIGHLIGHTS = [
    {
        "title": "Virtual Private Cloud (VPC)",
        "tag": "Networking",
        "detail": "Isolated 10.0.0.0/16 cloud network providing full IP addressing and traffic control.",
    },
    {
        "title": "Public Subnet & Route Table",
        "tag": "Routing",
        "detail": "10.0.1.0/24 subnet with 0.0.0.0/0 default route pointing to the Internet Gateway.",
    },
    {
        "title": "Security Group Firewall",
        "tag": "Security",
        "detail": "Stateful virtual firewall allowing HTTP (80) publicly and restricting SSH (22) to admin IP.",
    },
    {
        "title": "EC2 + Gunicorn + Flask",
        "tag": "Compute",
        "detail": "Production WSGI server managed by systemd serving the responsive Flask application.",
    },
]


def validate_contact_payload(payload: dict[str, Any]) -> tuple[dict[str, str], dict[str, str]]:
    """Validate and sanitize contact form input fields."""
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    organization = str(payload.get("organization", "")).strip()
    inquiry_type = str(payload.get("inquiry_type", "General Feedback")).strip()
    subject = str(payload.get("subject", "")).strip()
    message = str(payload.get("message", "")).strip()

    errors: dict[str, str] = {}

    if len(name) < 2 or len(name) > 80:
        errors["name"] = "Please enter your full name (2 to 80 characters)."

    if not email or len(email) > 120 or not EMAIL_REGEX.match(email):
        errors["email"] = "Please enter a valid email address."

    if len(organization) > 100:
        errors["organization"] = "Organization or college name must be 100 characters or fewer."

    if inquiry_type not in ALLOWED_INQUIRY_TYPES:
        inquiry_type = "General Feedback"

    if len(subject) < 3 or len(subject) > 120:
        errors["subject"] = "Please enter a subject (3 to 120 characters)."

    if len(message) < 10 or len(message) > 1500:
        errors["message"] = "Please write a message between 10 and 1500 characters."

    cleaned = {
        "name": name,
        "email": email,
        "organization": organization,
        "inquiry_type": inquiry_type,
        "subject": subject,
        "message": message,
    }
    return cleaned, errors


def save_submission(submissions_path: Path, record: dict[str, Any]) -> None:
    """Append a validated contact submission to a local JSON file."""
    submissions_path.parent.mkdir(parents=True, exist_ok=True)
    existing: list[dict[str, Any]] = []
    if submissions_path.exists():
        try:
            loaded = json.loads(submissions_path.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                existing = loaded
        except (OSError, json.JSONDecodeError):
            existing = []

    existing.append(record)
    submissions_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")


def create_app(config_class: type[Config] = Config) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    @app.route("/", methods=["GET"])
    def index():
        runtime_info = get_runtime_info()
        return render_template(
            "index.html",
            app_name=app.config["APP_NAME"],
            app_version=app.config["APP_VERSION"],
            runtime=runtime_info,
            highlights=PROJECT_HIGHLIGHTS,
            inquiry_types=sorted(ALLOWED_INQUIRY_TYPES),
        )

    @app.route("/health", methods=["GET"])
    def health():
        runtime_info = get_runtime_info()
        return jsonify(
            {
                "status": "healthy",
                "service": app.config["APP_NAME"],
                "version": app.config["APP_VERSION"],
                "environment": runtime_info["mode"],
                "is_aws": runtime_info["is_aws"],
                "server": runtime_info["server_software"],
                "python_version": runtime_info["python_version"],
                "uptime_seconds": runtime_info["uptime_seconds"],
                "timestamp_utc": runtime_info["timestamp_utc"],
            }
        ), 200

    @app.route("/api/status", methods=["GET"])
    def api_status():
        runtime_info = get_runtime_info()
        return jsonify({"ok": True, "runtime": runtime_info}), 200

    @app.route("/api/contact", methods=["POST"])
    def api_contact():
        if request.is_json:
            payload = request.get_json(silent=True) or {}
        else:
            payload = request.form.to_dict()

        if not isinstance(payload, dict):
            return jsonify(
                {
                    "ok": False,
                    "message": "Invalid request payload format.",
                    "errors": {},
                }
            ), 400

        cleaned, errors = validate_contact_payload(payload)
        if errors:
            return jsonify(
                {
                    "ok": False,
                    "message": "Please correct the highlighted form errors.",
                    "errors": errors,
                }
            ), 400

        submission_id = f"CD-{uuid.uuid4().hex[:8].upper()}"
        record = {
            "id": submission_id,
            "submitted_at_utc": datetime.now(timezone.utc).isoformat(),
            "environment": get_runtime_info()["mode"],
            **cleaned,
        }
        save_submission(Path(app.config["SUBMISSIONS_FILE"]), record)

        return jsonify(
            {
                "ok": True,
                "submission_id": submission_id,
                "message": (
                    f"Message received ({submission_id}). "
                    "Validated and stored by the CloudDeploy Flask backend."
                ),
                "data": {
                    "name": cleaned["name"],
                    "inquiry_type": cleaned["inquiry_type"],
                    "subject": cleaned["subject"],
                },
            }
        ), 201

    @app.route("/favicon.ico")
    def favicon():
        images_dir = Path(app.root_path) / "static" / "images"
        favicon_file = images_dir / "favicon.svg"
        if favicon_file.exists():
            return send_from_directory(images_dir, "favicon.svg", mimetype="image/svg+xml")
        return ("", 204)

    @app.errorhandler(404)
    def handle_404(error):  # noqa: ARG001
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": "Endpoint not found"}), 404
        return render_template("404.html", app_name=app.config["APP_NAME"]), 404

    @app.errorhandler(405)
    def handle_405(error):  # noqa: ARG001
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": "Method not allowed"}), 405
        return render_template("404.html", app_name=app.config["APP_NAME"]), 405

    @app.errorhandler(500)
    def handle_500(error):  # noqa: ARG001
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": "Internal server error"}), 500
        return render_template("500.html", app_name=app.config["APP_NAME"]), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host=app.config["HOST"],
        port=app.config["PORT"],
        debug=app.config["DEBUG"],
    )
