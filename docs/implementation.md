# Implementation Walkthrough

This document explains how each layer of **CloudDeploy** is implemented in code and infrastructure files.

---

## 1. Configuration & Honest Environment Detection (`config.py`)

- Loads optional variables from `.env` using `python-dotenv`.
- `get_runtime_info()` gathers real host details:
  - **Environment detection (`_detect_aws_ec2()`)**: Checks `DEPLOYMENT_ENV`, `EC2_INSTANCE_ID`, and (on Linux hosts) `/sys/hypervisor/uuid` or `/sys/devices/virtual/dmi/id/product_uuid` for the `ec2` hypervisor prefix. When run on a student's local computer, it always reports `local` (`is_aws = False`).
  - **WSGI Server detection**: Checks `SERVER_SOFTWARE` / Gunicorn markers to distinguish between `Flask Development Server (Werkzeug)` and `Gunicorn WSGI`.
  - **Live metrics**: Returns hostname, OS platform, Python version, target AWS region, and process uptime in seconds.

---

## 2. Flask Backend (`app.py`)

- Uses an application factory (`create_app(Config)`) and exposes a module-level `app` object so both `python app.py` and `gunicorn app:app` work cleanly.
- **Routes**:
  - `GET /`: Renders `templates/index.html` with live `runtime`, `highlights`, and `inquiry_types`.
  - `GET /health`: Returns `200 OK` JSON health telemetry for monitoring or load-balancer checks.
  - `GET /api/status`: Returns live runtime details consumed by the dashboard's **Refresh Status** button.
  - `POST /api/contact`: Parses JSON or form data, calls `validate_contact_payload()`, enforces name (2–80 chars), email regex, subject (3–120 chars), and message (10–1500 chars), saves valid entries to `instance/contact_submissions.json` with a `CD-XXXXXXXX` reference ID, and returns HTTP `201` (or HTTP `400` with per-field errors).
- **Error Handling**: Custom handlers return branded `404.html` / `500.html` pages for browser paths and structured JSON for `/api/*` paths.

---

## 3. Frontend UI (`templates/`, `static/css/style.css`, `static/js/script.js`)

- **Design**: Dark navy (`#050b18`) and electric blue (`#38bdf8` / `#3b82f6`) theme using CSS Grid/Flexbox, custom SVG icons, and scroll-reveal transitions.
- **10 Complete Sections**: Home (Hero), About Cloud Computing, Project Overview, AWS Cloud Architecture, Cloud Infrastructure, Technology Stack, Features, Deployment Information, Contact, and Footer.
- **Interactivity (`script.js`)**:
  - Responsive hamburger drawer (`#navToggle` / `#mobileMenu`) for tablet and mobile screens.
  - Scroll-spy active link highlighting via `IntersectionObserver`.
  - Interactive 6-layer AWS Architecture inspector updating protocol and target metadata on click.
  - Live `/health` probe button and `/api/status` refresh button.
  - Client + server validated Contact Form using `fetch('/api/contact')`.

---

## 4. AWS Infrastructure & EC2 Scripts (`infrastructure/`, `deployment/`)

- `infrastructure/cloudformation.yaml` provisions `CloudDeployVPC` (`10.0.0.0/16`), `PublicSubnet` (`10.0.1.0/24`), `CloudDeployInternetGateway`, `PublicRouteTable` with `0.0.0.0/0`, `WebServerSecurityGroup` (Port 80 public, Port 22 restricted to `AllowedSSHLocation`), and `WebServerInstance` (`t2.micro`, Amazon Linux 2023 via SSM parameter).
- `deployment/setup.sh` sets up a Python virtual environment in `/opt/clouddeploy/venv`, generates a random `SECRET_KEY` in `.env`, installs `deployment/gunicorn.service` as a `systemd` daemon on `127.0.0.1:8000`, and configures Nginx as a reverse proxy on Port 80.
