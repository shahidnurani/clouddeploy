# Cloud Computing Fundamentals — Practical Project Report

---

## 1. Project Title
**Deploy a Scalable Web App on a Cloud Provider (CloudDeploy on Amazon Web Services)**

---

## 2. Introduction
Modern web applications require reliable hosting, isolated networking, predictable security rules, and the ability to scale as user traffic grows. Traditional on-premise servers demand upfront hardware purchases, manual operating system maintenance, and complex network wiring. Cloud computing solves these problems by providing virtualized infrastructure on demand over the internet.

**CloudDeploy** is a practical cloud computing project built using **Python**, **Flask**, **HTML5**, **CSS3**, **JavaScript**, and **Gunicorn**, paired with **AWS CloudFormation** Infrastructure as Code (IaC). The application serves as both a working web portal (including health monitoring and validated backend APIs) and an interactive demonstration of AWS VPC networking and EC2 deployment.

---

## 3. Aim
To design, develop, locally verify, and prepare a scalable Python/Flask web application (**CloudDeploy**) for deployment on **Amazon Web Services (AWS)** inside a custom Virtual Private Cloud (VPC) with a Public Subnet, Internet Gateway, Route Table, Security Group, Gunicorn WSGI server, and Amazon EC2 instance.

---

## 4. Objectives
1. Build a modern, responsive, multi-section web application with working navigation, backend validation, health checks (`/health`), and custom error pages (`404`, `500`).
2. Implement honest runtime environment detection so the website clearly indicates whether it is running locally or on an AWS EC2 instance.
3. Design a beginner-friendly, secure AWS network topology using VPC, Public Subnet, Internet Gateway, Route Table (`0.0.0.0/0`), Security Group, and EC2 (`t2.micro`).
4. Automate AWS resource creation via an AWS CloudFormation YAML template without hardcoding credentials or exposing SSH to `0.0.0.0/0`.
5. Prepare production server scripts using Gunicorn, `systemd`, and Nginx, and validate the local application through automated tests and browser inspection.

---

## 5. Problem Statement
Beginner developers often build web applications that work on `127.0.0.1` (localhost) using Flask's built-in development server, which is single-threaded and not suitable for production traffic. Moving an application to the public cloud requires configuring isolated networks, routing rules, firewalls, production WSGI workers, and secure environment variables. Without repeatable Infrastructure as Code and setup automation, cloud deployments are error-prone and difficult to reproduce.

---

## 6. Technologies Used

| Category | Technology | Role in Project |
| :--- | :--- | :--- |
| **Programming Language** | Python 3 | Backend logic, configuration, validation, automated tests |
| **Web Framework** | Flask 3 | Routing, Jinja2 HTML rendering, REST JSON endpoints |
| **WSGI Server** | Gunicorn | Multi-worker production HTTP server for Linux EC2 |
| **Reverse Proxy** | Nginx | Public Port 80 listener forwarding requests to Gunicorn |
| **Frontend** | HTML5, CSS3, JavaScript | Responsive UI, SVG diagrams, Fetch API interactivity |
| **Infrastructure as Code** | AWS CloudFormation (YAML) | Declarative AWS VPC & EC2 provisioning |
| **Automation & OS** | Bash, systemd, Amazon Linux 2023 | EC2 bootstrap and background service supervision |

---

## 7. AWS Cloud Services
The project utilizes the following core Amazon Web Services components:
- **Amazon VPC (Virtual Private Cloud)**: Isolated private cloud network.
- **Amazon EC2 (Elastic Compute Cloud)**: Virtual server (`t2.micro`) hosting the web app.
- **Internet Gateway (IGW)**: Connects the VPC to the public internet.
- **Route Tables & Subnets**: Controls IP allocation and packet routing.
- **Security Groups**: Acts as a stateful virtual firewall for the EC2 instance.
- **AWS CloudFormation**: Provisions and deletes the entire stack cleanly as code.

---

## 8. VPC Configuration
- **Resource**: `CloudDeployVPC` (`AWS::EC2::VPC`)
- **CIDR Block**: `10.0.0.0/16` (provides 65,536 private IPv4 addresses)
- **DNS Settings**: `EnableDnsSupport: true` and `EnableDnsHostnames: true` so instances receive internal and public DNS names automatically.

---

## 9. Public Subnet Configuration
- **Resource**: `PublicSubnet` (`AWS::EC2::Subnet`)
- **CIDR Block**: `10.0.1.0/24` (256 total IPs; 251 usable AWS host IPs)
- **Availability Zone**: Selected dynamically via `!Select [0, !GetAZs ""]`
- **Public IP Assignment**: `MapPublicIpOnLaunch: true` ensures the EC2 instance launched inside this subnet receives a reachable Public IPv4 address.

---

## 10. Internet Gateway
- **Resource**: `CloudDeployInternetGateway` (`AWS::EC2::InternetGateway`)
- **Attachment**: Attached to `CloudDeployVPC` via `AWS::EC2::VPCGatewayAttachment`.
- **Function**: Enables bidirectional communication between resources in the public subnet and the public internet by performing 1:1 NAT between private and public IPv4 addresses.

---

## 11. Route Table
- **Resource**: `PublicRouteTable` (`AWS::EC2::RouteTable`)
- **Routes**:
  - `10.0.0.0/16 -> local` (automatically created for intra-VPC communication)
  - `0.0.0.0/0 -> CloudDeployInternetGateway` (default route sending external traffic to the Internet Gateway)
- **Association**: Linked to `PublicSubnet` via `AWS::EC2::SubnetRouteTableAssociation`.

---

## 12. EC2 Configuration
- **Resource**: `WebServerInstance` (`AWS::EC2::Instance`)
- **Instance Type**: `t2.micro` (AWS Free-Tier eligible: 1 vCPU, 1 GiB RAM)
- **Operating System**: Latest Amazon Linux 2023 AMI resolved dynamically via AWS SSM Parameter (`/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64`).
- **Security Group (`WebServerSecurityGroup`)**:
  - **Inbound TCP 80**: Allowed from `0.0.0.0/0` so visitors can access the website.
  - **Inbound TCP 22 (SSH)**: Restricted strictly to `AllowedSSHLocation` (the student's personal IP CIDR `x.x.x.x/32`).
  - **Outbound**: Allowed for OS updates and `pip` package installation.

---

## 13. Application Development
- **`config.py`**: Reads `.env` variables via `python-dotenv` and implements `get_runtime_info()` to accurately distinguish between local development and AWS EC2.
- **`app.py`**: Implements:
  - `GET /`: Renders the 10-section responsive web interface (`templates/index.html`).
  - `GET /health`: Returns HTTP `200 OK` JSON health status (`status`, `environment`, `is_aws`, `uptime_seconds`, `python_version`).
  - `GET /api/status`: Returns real-time runtime telemetry for the dashboard UI.
  - `POST /api/contact`: Validates contact form fields (name, email regex, subject, message length) and persists valid records to `instance/contact_submissions.json`.
  - Custom `404` and `500` error pages (`templates/404.html`, `templates/500.html`).
- **Frontend (`style.css`, `script.js`)**: Implements responsive desktop/tablet/mobile layouts, mobile hamburger menu, interactive AWS layer inspector, live `/health` probe, and AJAX contact form handling.

---

## 14. Deployment Method
1. Deploy `infrastructure/cloudformation.yaml` in the AWS CloudFormation Console (or AWS CLI) using an EC2 Key Pair and your personal `/32` IP for `AllowedSSHLocation`.
2. Copy the `clouddeploy/` directory to `/opt/clouddeploy` on the EC2 instance using `scp`.
3. Run `sudo ./deployment/setup.sh` to create a Python virtual environment, install `requirements.txt` (including Gunicorn), generate a random `SECRET_KEY` in `.env`, register `deployment/gunicorn.service` with `systemd`, and configure Nginx on Port 80.
4. Access `http://<EC2_PUBLIC_IP>/` and `http://<EC2_PUBLIC_IP>/health` to confirm `is_aws: true`.

---

## 15. Architecture Diagram
The complete architecture diagram is saved at `diagrams/aws-architecture.svg` (and embedded in the live website at `static/images/aws-architecture.svg`):

```text
USER
 ↓
INTERNET
 ↓
INTERNET GATEWAY
 ↓
AWS VPC (10.0.0.0/16)
 ↓
PUBLIC SUBNET (10.0.1.0/24)
 ↓
SECURITY GROUP (HTTP 80 Open / SSH 22 Restricted)
 ↓
EC2 INSTANCE (t2.micro, Amazon Linux 2023)
 ↓
NGINX (Port 80) -> GUNICORN WSGI (127.0.0.1:8000)
 ↓
FLASK WEB APPLICATION (CloudDeploy)
```

---

## 16. Testing
Automated unit tests (`tests/test_app.py`) and live browser inspections (desktop and `390x844` mobile viewports) were executed locally. All 8 unit tests passed, all endpoints (`/`, `/health`, `/api/status`, `/api/contact`, `404`, `405`) returned expected HTTP codes and JSON payloads, zero browser console errors occurred, and a detected mobile horizontal overflow in `#infrastructure` was fixed and re-verified. Detailed evidence is recorded in `docs/testing-report.md`.

*Note: Live AWS EC2 deployment testing is pending execution by the student in their own AWS account.*

---

## 17. Results
- Successfully built a complete, locally runnable and cloud-ready Flask web application (`CloudDeploy`) with honest local vs. AWS detection.
- Created a valid AWS CloudFormation template containing every mandatory VPC, Subnet, IGW, Route Table, Security Group, and EC2 resource.
- Verified local execution, responsive UI, form validation, and automated tests without errors.

---

## 18. Conclusion
This practical project demonstrates the end-to-end engineering workflow required to move a Python web application from local development to a secure, scalable AWS cloud architecture. By combining Flask, Gunicorn, CloudFormation, and automated testing, the system follows modern DevOps and cloud security best practices while remaining clear and approachable for beginner cloud computing students.

---

## 19. Future Scope
1. **HTTPS / SSL Encryption**: Attach an AWS Application Load Balancer (ALB) and AWS Certificate Manager (ACM) SSL certificate for HTTPS on Port 443.
2. **Auto Scaling & Multi-AZ**: Add a second Public/Private Subnet in Availability Zone B with an Auto Scaling Group behind the ALB for high availability.
3. **Managed Database**: Replace local JSON contact storage with Amazon RDS (PostgreSQL) or Amazon DynamoDB inside a Private Subnet.
4. **CI/CD Pipeline**: Automate testing and EC2 deployment via GitHub Actions or AWS CodeDeploy.
