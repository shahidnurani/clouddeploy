# Testing Report — CloudDeploy

This report documents only tests actually executed and observed on the project in the local workspace. Live AWS CloudFormation provisioning and live EC2 public-IP checks have **not** been executed here because AWS resources require the user's own AWS account and explicit approval.

---

## 1. Automated Unit Test Suite (`tests/test_app.py`)

**Command executed:**
```bash
python -m unittest discover -s tests -v
```

**Observed Results (8/8 Passed):**

| Test Case | Purpose | Result |
| :--- | :--- | :--- |
| `test_homepage_loads_with_all_sections` | Verifies `GET /` returns HTTP 200 and renders all required sections and honest local status | **PASS** |
| `test_static_assets_accessible` | Verifies CSS, JS, favicon SVG, and `aws-architecture.svg` return HTTP 200 | **PASS** |
| `test_health_endpoint` | Verifies `GET /health` returns HTTP 200 JSON with `status="healthy"`, `environment="local"`, `is_aws=False` | **PASS** |
| `test_api_status_endpoint` | Verifies `GET /api/status` returns HTTP 200 JSON with valid runtime telemetry | **PASS** |
| `test_contact_validation_rejects_invalid_input` | Verifies `POST /api/contact` rejects short/invalid fields with HTTP 400 and per-field errors | **PASS** |
| `test_contact_valid_submission_persists_record` | Verifies valid `POST /api/contact` returns HTTP 201, generates `CD-...` ID, and writes JSON | **PASS** |
| `test_error_handlers` | Verifies HTML `404`, JSON `/api/* 404`, and JSON `405` responses | **PASS** |
| `test_cloudformation_template_and_diagram_exist` | Verifies mandatory AWS resource types in `cloudformation.yaml` and labels in `aws-architecture.svg` | **PASS** |

---

## 2. Live Server & Browser Verification (`http://127.0.0.1:5000`)

The Flask server was started locally (`python app.py`) and inspected in a real headless browser across desktop and mobile (`390x844`) viewports:

1. **Initial Load & Console Check**: HTTP 200 on `/`, CSS, JS, and `aws-architecture.svg` (`745.8x863.3px`). Zero JavaScript console errors.
2. **Hero `/health` Probe**: Clicking **Ping /health Endpoint** displayed live output: `HTTP 200 | status=healthy | env=local`.
3. **Interactive AWS Layer Inspector**: Clicking architecture layers updated the inspector panel (`Layer 1/6` -> `Layer 5/6` -> `Layer 6/6`).
4. **Honest Deployment Status**: Clicking **Refresh Status** queried `GET /api/status` and displayed `Running Locally (Pre-Deployment)` and `Deployed on AWS: No (Local Machine)`.
5. **Contact Form Validation & Submission**:
   - Empty/invalid submission displayed field errors and red error banner.
   - Valid submission returned HTTP 201 with confirmation ID `CD-6A2D9D95` and green success banner.
6. **Responsive Mobile Check (`390x844`) & Bug Fix**:
   - Mobile hamburger menu (`#navToggle`) opened `#mobileMenu` cleanly with all 9 links.
   - **Defect Found & Fixed**: Initial mobile check detected `11.4px` horizontal overflow in `#infrastructure` caused by `.infra-head` (`Connectivity` + `AWS::EC2::InternetGateway`) not wrapping on narrow screens.
   - **Fix Applied**: Added `flex-wrap: wrap` to `.infra-head`, `min-width: 0` on card classes, `overflow-wrap: anywhere` on `code`, and `overflow-x: clip` on `html, body` in `static/css/style.css`.
   - **Re-Verification**: Reloaded `http://127.0.0.1:5000` at `390x844`; all `.infra-card` elements aligned within `345.2px` inside `body` (`375.2px`), with zero overflowing elements and zero horizontal scroll.

---

## 3. AWS Infrastructure File Checks

- Validated `diagrams/aws-architecture.svg` parses cleanly as valid XML.
- Verified `infrastructure/cloudformation.yaml` includes `AWS::EC2::VPC`, `AWS::EC2::Subnet`, `AWS::EC2::InternetGateway`, `AWS::EC2::VPCGatewayAttachment`, `AWS::EC2::RouteTable`, `AWS::EC2::Route` (`0.0.0.0/0`), `AWS::EC2::SecurityGroup`, `AWS::EC2::Instance`, and `AllowedSSHLocation` (without any hardcoded credentials or `0.0.0.0/0` SSH default).

---

## 4. Pending Verification (Requires User AWS Account)

- Deploying `infrastructure/cloudformation.yaml` in AWS CloudFormation (`aws cloudformation deploy` or AWS Console).
- Running `deployment/setup.sh` on the provisioned EC2 instance.
- Verifying `http://<EC2_PUBLIC_IP>/health` returns `"is_aws": true` from a public browser.
