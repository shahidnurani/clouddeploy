# AWS Cloud Architecture Specification

## Traffic Flow Overview

```text
USER (Browser)
  |
  v  HTTP (Port 80)
PUBLIC INTERNET
  |
  v
INTERNET GATEWAY (IGW)
  |
  v
AWS VPC (10.0.0.0/16)
  |---> Public Route Table (0.0.0.0/0 -> IGW)
  v
PUBLIC SUBNET (10.0.1.0/24)
  |
  v
SECURITY GROUP (TCP 80: 0.0.0.0/0 | TCP 22: Admin IP/32)
  |
  v
EC2 INSTANCE (Amazon Linux / Ubuntu, t2.micro)
  |
  v
NGINX (Port 80 Reverse Proxy) -> GUNICORN WSGI (127.0.0.1:8000)
  |
  v
FLASK WEB APPLICATION (CloudDeploy)
```

## Component Responsibilities

| Component | AWS Resource Type | Configuration | Purpose |
| :--- | :--- | :--- | :--- |
| **VPC** | `AWS::EC2::VPC` | `10.0.0.0/16`, DNS enabled | Logical network isolation |
| **Public Subnet** | `AWS::EC2::Subnet` | `10.0.1.0/24`, `MapPublicIpOnLaunch: true` | Hosts public-facing compute |
| **Internet Gateway** | `AWS::EC2::InternetGateway` | Attached to VPC | Enables internet ingress/egress |
| **Route Table** | `AWS::EC2::RouteTable` | `0.0.0.0/0 -> IGW` | Routes external traffic |
| **Security Group** | `AWS::EC2::SecurityGroup` | HTTP 80 public, SSH 22 restricted | Stateful firewall protection |
| **EC2 Instance** | `AWS::EC2::Instance` | `t2.micro`, KeyPair, UserData | Runs Python, Gunicorn & Flask |

## Security Design Choices

1. **No Open SSH (`0.0.0.0/0`)**: The `AllowedSSHLocation` CloudFormation parameter enforces a specific CIDR block (typically `YOUR_IP/32`), blocking automated internet SSH brute-force bots.
2. **No Hardcoded Credentials**: The codebase uses `.env` and environment variables (`os.getenv`) rather than embedding AWS access keys or secret keys.
3. **Least-Privilege Process Model**: Gunicorn runs under a systemd service binding to `127.0.0.1:8000` while Nginx serves Port 80 publicly, avoiding running Python application code with root privileges.
4. **Honest Environment Detection**: `config.py` inspects explicit environment configuration and Linux EC2 hypervisor/DMI signatures (`/sys/hypervisor/uuid` or `/sys/devices/virtual/dmi/id/product_uuid`) so local runs never claim to be live on AWS.
