# Project Aim, Objectives & Learning Outcomes

## Aim
To design, build, test, and prepare a scalable Python/Flask web application (**CloudDeploy**) for production deployment on **Amazon Web Services (AWS)** using a custom Virtual Private Cloud (VPC), Public Subnet, Internet Gateway, Route Table, Security Group, Gunicorn WSGI server, and Amazon EC2.

## Core Objectives

1. **Full-Stack Web Development**
   - Develop a clean, responsive, dark-themed web application using Python, Flask, HTML5, CSS3, and JavaScript.
   - Implement working routes (`/`, `/health`, `/api/status`, `/api/contact`) along with custom `404` and `500` error pages.
   - Validate contact form inputs on both the browser and the Flask backend before storing submissions.

2. **Cloud Networking & VPC Design**
   - Design a logically isolated AWS Virtual Private Cloud (`10.0.0.0/16`).
   - Provision a Public Subnet (`10.0.1.0/24`) with automatic Public IPv4 assignment.
   - Configure an Internet Gateway and Public Route Table (`0.0.0.0/0 -> IGW`) to allow internet connectivity.

3. **Cloud Security Hardening**
   - Configure a stateful AWS Security Group allowing HTTP traffic (`Port 80`) from users while restricting SSH administrative access (`Port 22`) strictly to the developer's public IP address (`YOUR_IP/32`).
   - Store environment settings in `.env` variables rather than hardcoding secrets or AWS credentials.

4. **Production WSGI & Infrastructure as Code (IaC)**
   - Package the entire AWS infrastructure declaratively using AWS CloudFormation (`infrastructure/cloudformation.yaml`).
   - Provide automated EC2 bootstrap scripts (`deployment/setup.sh`, `deployment/deploy.sh`) and a `systemd` unit (`deployment/gunicorn.service`) to run Flask behind Gunicorn and Nginx.

5. **Verification & Documentation**
   - Verify local functionality through automated unit tests and live browser inspection across desktop and mobile viewports.
   - Document architecture, testing results, and AWS deployment steps clearly for college practical evaluation and viva examination.
