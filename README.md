# CloudDeploy — Deploy a Scalable Web App on AWS

**CloudDeploy** is a complete Cloud Computing Fundamentals practical project. It combines a responsive Python/Flask web application (`CloudDeploy`) with production Gunicorn configuration, systemd service management, a custom AWS CloudFormation Infrastructure-as-Code (IaC) template, an architecture diagram, automated tests, and full college submission documentation.

---

## Project Folder Structure

```text
clouddeploy/
├── app.py                        # Flask application, routes, validation & error handlers
├── config.py                     # Environment config & honest local vs AWS EC2 detection
├── requirements.txt              # Python dependencies (Flask, python-dotenv, Werkzeug, Gunicorn)
├── README.md                     # Project overview, quickstart & submission checklist
├── .gitignore                    # Excludes .env, venv, __pycache__, instance/, *.pem, *.zip
├── .env.example                  # Sample environment variables (no real secrets)
│
├── templates/
│   ├── index.html                # Responsive 10-section landing & status dashboard
│   ├── 404.html                  # Custom HTTP 404 error page
│   └── 500.html                  # Custom HTTP 500 error page
│
├── static/
│   ├── css/style.css             # Dark navy & blue gradient responsive theme
│   ├── js/script.js              # Mobile nav, layer inspector, /health probe & contact form JS
│   └── images/
│       ├── favicon.svg           # Site icon
│       └── aws-architecture.svg  # Architecture SVG rendered in the web UI
│
├── infrastructure/
│   ├── cloudformation.yaml       # AWS VPC, Public Subnet, IGW, Route Table, SG & EC2 IaC
│   ├── architecture.md           # Network topology & security design explanation
│   └── aws-deployment-guide.md   # Step-by-step AWS deployment & cost guide
│
├── deployment/
│   ├── setup.sh                  # First-time EC2 setup (venv, .env, systemd, Nginx)
│   ├── deploy.sh                 # App update & health verification script
│   └── gunicorn.service          # systemd unit file for Gunicorn WSGI server
│
├── docs/
│   ├── project-report.md         # Complete college practical report
│   ├── objectives.md             # Aim, objectives & learning outcomes
│   ├── implementation.md         # Code & infrastructure walkthrough
│   ├── testing-report.md         # Real local & browser test results
│   └── viva-questions.md         # Viva questions with beginner-friendly answers
│
├── diagrams/
│   └── aws-architecture.svg      # Printable/standalone AWS architecture diagram
│
└── tests/
    └── test_app.py               # Automated unittest suite
```

---

## Quick Start (Run Locally)

1. Open a terminal inside the `clouddeploy/` folder:
   ```bash
   cd clouddeploy
   ```
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: On Linux/AWS EC2, `gunicorn` is installed automatically; on Windows, `requirements.txt` skips `gunicorn` via environment markers so `python app.py` runs without error.)*
3. Start the Flask web server:
   ```bash
   python app.py
   ```
4. Open your browser at:
   - Website: `http://127.0.0.1:5000/`
   - Health Endpoint: `http://127.0.0.1:5000/health`
   - Status API: `http://127.0.0.1:5000/api/status`

5. Run automated tests:
   ```bash
   python -m unittest discover -s tests -v
   ```

---

## Honest Runtime Status

CloudDeploy never fakes cloud status:
- When run on your laptop/PC, the UI badge and `/health` endpoint clearly report **`Running Locally (Pre-Deployment)`** (`is_aws: false`).
- When deployed on an Amazon EC2 Linux instance, `config.py` detects EC2 hypervisor/DMI markers (or `DEPLOYMENT_ENV=aws`) and reports **`Deployed on AWS EC2`** (`is_aws: true`).

---

## Deploying to AWS (Manual Approval Required)

No AWS resources are created automatically from your local workspace. Review [infrastructure/aws-deployment-guide.md](infrastructure/aws-deployment-guide.md) for possible Free-Tier/billing details and step-by-step CloudFormation deployment instructions.

---

## College Submission Screenshot Checklist

Capture these real screenshots yourself when preparing your final printed/PDF submission:

1. **Local Execution**: Terminal running `python app.py` and `python -m unittest discover -s tests -v`.
2. **Homepage Hero & Status**: Browser showing `http://127.0.0.1:5000/` with the local status badge.
3. **Interactive AWS Architecture**: Screenshot of the AWS Architecture section & SVG diagram.
4. **Health Check JSON**: Browser or terminal output of `GET /health`.
5. **Contact Form Validation & Success**: Screenshot showing HTTP 201 confirmation ID (`CD-...`).
6. **AWS CloudFormation Stack** *(after you deploy on your AWS account)*: `CREATE_COMPLETE` status & Outputs tab.
7. **AWS VPC & EC2 Console** *(after you deploy)*: VPC (`10.0.0.0/16`), Public Subnet (`10.0.1.0/24`), Security Group rules, and running `t2.micro` EC2 instance.
8. **Live AWS Public IP**: Browser showing `http://<EC2_PUBLIC_IP>/` displaying **Deployed on AWS EC2**.
