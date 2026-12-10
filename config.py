"""Application configuration and honest runtime environment detection."""

from __future__ import annotations

import os
import platform
import socket
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

APP_START_TIME = time.monotonic()


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _detect_aws_ec2() -> tuple[bool, str]:
    """Detect whether the app is genuinely running on an AWS EC2 instance.

    Never fabricates AWS status: returns (True, reason) only when explicit
    deployment config or genuine EC2 host markers are present.
    """
    explicit_env = os.getenv("DEPLOYMENT_ENV", "auto").strip().lower()
    if explicit_env == "local":
        return False, "Configured explicitly as local environment"
    if explicit_env == "aws":
        return True, "Configured via DEPLOYMENT_ENV=aws"

    if os.getenv("EC2_INSTANCE_ID"):
        return True, "Detected EC2_INSTANCE_ID environment variable"

    # On Linux EC2 instances, hypervisor/DMI UUIDs typically start with "ec2".
    if platform.system().lower() == "linux":
        dmi_paths = (
            Path("/sys/hypervisor/uuid"),
            Path("/sys/devices/virtual/dmi/id/product_uuid"),
        )
        for path in dmi_paths:
            try:
                if path.exists():
                    content = path.read_text(encoding="utf-8", errors="ignore").strip().lower()
                    if content.startswith("ec2"):
                        return True, f"Detected EC2 hypervisor signature in {path.name}"
            except OSError:
                continue

    return False, "Running on local workstation / non-EC2 host"


def get_runtime_info() -> dict[str, object]:
    """Return real, verifiable runtime and deployment environment telemetry."""
    is_aws, detection_reason = _detect_aws_ec2()
    wsgi_software = os.getenv("SERVER_SOFTWARE", "").strip()
    if "gunicorn" in wsgi_software.lower():
        server_name = wsgi_software
    elif os.getenv("GUNICORN_CMD_ARGS") or "gunicorn" in os.getenv("_", "").lower():
        server_name = "Gunicorn WSGI"
    else:
        server_name = "Flask Development Server (Werkzeug)"

    uptime_seconds = round(time.monotonic() - APP_START_TIME, 1)

    return {
        "mode": "aws_ec2" if is_aws else "local",
        "is_aws": is_aws,
        "status_badge": "Deployed on AWS EC2" if is_aws else "Running Locally (Pre-Deployment)",
        "detection_reason": detection_reason,
        "hostname": socket.gethostname(),
        "platform": f"{platform.system()} {platform.release()}",
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
        "server_software": server_name,
        "aws_region": os.getenv("AWS_REGION", "ap-south-1"),
        "vpc_cidr": os.getenv("AWS_VPC_CIDR", "10.0.0.0/16"),
        "subnet_cidr": os.getenv("AWS_SUBNET_CIDR", "10.0.1.0/24"),
        "instance_type": os.getenv("AWS_INSTANCE_TYPE", "t2.micro"),
        "uptime_seconds": uptime_seconds,
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }


class Config:
    """Flask application configuration."""

    APP_NAME = os.getenv("APP_NAME", "CloudDeploy")
    APP_VERSION = "1.0.0"
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = _parse_bool(os.getenv("FLASK_DEBUG"), default=(FLASK_ENV == "development"))
    SECRET_KEY = os.getenv("SECRET_KEY", "clouddeploy-local-dev-secret-key")
    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "5000"))
    JSON_SORT_KEYS = False
    SUBMISSIONS_FILE = Path(
        os.getenv(
            "CONTACT_SUBMISSIONS_FILE",
            str(BASE_DIR / "instance" / "contact_submissions.json"),
        )
    )
