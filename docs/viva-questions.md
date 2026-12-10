# Viva Questions & Answers — CloudDeploy Practical

### 1. What is the main objective of your Cloud Computing project?
**Answer:** The objective is to build a functional Python/Flask web application (**CloudDeploy**) and prepare a complete, secure AWS cloud infrastructure using a custom VPC, Public Subnet, Internet Gateway, Route Table, Security Group, Gunicorn WSGI server, and Amazon EC2.

---

### 2. Why did you create a custom AWS VPC instead of just launching EC2 anywhere?
**Answer:** A custom VPC (`10.0.0.0/16`) gives us full control over IP addressing, subnet segmentation, route tables, and security boundaries. It isolates our cloud application logically from other networks in AWS.

---

### 3. What is the difference between a Public Subnet and a Private Subnet?
**Answer:** A **Public Subnet** has a Route Table entry (`0.0.0.0/0`) pointing to an **Internet Gateway**, allowing instances with Public IPv4 addresses to communicate with the internet. A **Private Subnet** has no direct route to an Internet Gateway and is used for internal resources like databases.

---

### 4. What does the Internet Gateway (IGW) do?
**Answer:** An Internet Gateway is a horizontally scaled, redundant VPC component that connects the VPC to the public internet and performs NAT between an EC2 instance's private IP (`10.0.1.x`) and its public IPv4 address.

---

### 5. Explain the purpose of `0.0.0.0/0` in the Route Table.
**Answer:** `0.0.0.0/0` represents all IPv4 addresses outside the VPC. Adding a route `0.0.0.0/0 -> Internet Gateway` tells the subnet to forward any internet-bound traffic through the Internet Gateway, while traffic inside `10.0.0.0/16` stays `local`.

---

### 6. How does an AWS Security Group protect the EC2 instance?
**Answer:** A Security Group acts as a **stateful virtual firewall** at the instance's network interface. In CloudDeploy, it allows inbound HTTP traffic on **Port 80** (`0.0.0.0/0`) for web visitors while restricting SSH administrative access on **Port 22** strictly to the developer's own IP (`YOUR_IP/32`).

---

### 7. Why do we use Gunicorn instead of running `python app.py` in production on AWS?
**Answer:** Flask's built-in development server (`Werkzeug`) is designed only for local debugging and handles requests sequentially. **Gunicorn** is a production-ready WSGI HTTP server that spawns multiple worker processes to handle concurrent user traffic reliably, managed by `systemd`.

---

### 8. Why is Nginx placed in front of Gunicorn in `deployment/setup.sh`?
**Answer:** Standard HTTP runs on Port 80, which requires root privileges on Linux. Nginx listens safely on Port 80, handles client connections efficiently, and proxies requests to Gunicorn running locally as a non-root user on `127.0.0.1:8000`.

---

### 9. What is Infrastructure as Code (IaC), and which tool did you use?
**Answer:** IaC means defining cloud networking and servers in version-controlled configuration files rather than clicking manually in the console. We used **AWS CloudFormation** (`infrastructure/cloudformation.yaml`), which creates and deletes the entire VPC, subnet, IGW, security group, and EC2 instance repeatably.

---

### 10. How does your website know whether it is running locally or on AWS?
**Answer:** In `config.py`, `_detect_aws_ec2()` checks environment variables (`DEPLOYMENT_ENV`, `EC2_INSTANCE_ID`) and, on Linux, inspects hypervisor/DMI UUID files (`/sys/hypervisor/uuid` or `/sys/devices/virtual/dmi/id/product_uuid`) for an `ec2` signature. On a student's laptop, it honestly reports `Running Locally (Pre-Deployment)` (`is_aws: false`).

---

### 11. What is the purpose of the `/health` endpoint?
**Answer:** `GET /health` returns a fast JSON response (`200 OK`) containing service status, environment mode, Python version, and uptime. Cloud load balancers and monitoring tools poll `/health` to verify the application is alive.

---

### 12. How do you avoid unnecessary AWS charges after your college demo?
**Answer:** First, we use Free-Tier eligible `t2.micro` instead of larger instances or paid RDS/ALB services. Second, because everything is defined in one CloudFormation stack, we can delete the entire infrastructure cleanly with one click or `aws cloudformation delete-stack`.
