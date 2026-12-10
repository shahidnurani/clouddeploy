# AWS Deployment Guide (Beginner-Friendly Step-by-Step)

This guide explains how to deploy **CloudDeploy** onto Amazon Web Services using the included CloudFormation template and setup scripts.

> **Important Cost & Safety Note:**
> Creating AWS resources happens only when **you** run the CloudFormation deployment in your own AWS account. Nothing is deployed automatically from your local workspace.

---

## Possible AWS Charges Before Deployment

| Resource | Free-Tier Eligibility | Estimated Cost Outside Free Tier |
| :--- | :--- | :--- |
| **Amazon VPC, Subnets, Route Tables, IGW, Security Groups** | Always free | \$0.00 |
| **EC2 Instance (`t2.micro`)** | 750 hours/month free for the first 12 months on new AWS accounts | ~\$0.0116/hour (~₹1/hr) if Free Tier is exhausted |
| **EBS Root Volume (8–30 GB gp3)** | Up to 30 GB/month free in Free Tier | ~\$0.08/GB-month if over 30 GB |
| **Public IPv4 Address** | AWS charges \$0.005/hour for public IPv4 addresses (note: Free Tier includes 750 hrs of in-use public IPv4 on EC2 for eligible accounts under AWS Free Tier updates, otherwise ~\$3.60/month) | ~\$0.005/hour |

**Tip:** Delete the CloudFormation stack immediately after completing your college demo/viva to prevent ongoing hourly charges.

---

## Step 1: Prepare Prerequisites in AWS Console

1. Sign in to the **AWS Management Console** and choose a region (e.g., `ap-south-1` Mumbai or `us-east-1` N. Virginia).
2. Open **EC2 -> Key Pairs -> Create key pair**:
   - Name: `clouddeploy-key`
   - Type: `RSA`, Format: `.pem`
   - Save the downloaded `.pem` file securely (never upload it to GitHub).
3. Find your current public IPv4 address (for example by visiting `https://checkip.amazonaws.com/`). Append `/32`, e.g., `203.0.113.10/32`.

---

## Step 2: Deploy Infrastructure Using CloudFormation

### Option A: AWS Console (Easiest for Beginners)
1. Open **AWS CloudFormation -> Create stack -> With new resources (standard)**.
2. Choose **Upload a template file** and select `infrastructure/cloudformation.yaml`.
3. Fill in the stack parameters:
   - **Stack name**: `clouddeploy-stack`
   - **AllowedSSHLocation**: `<YOUR_PUBLIC_IP>/32`
   - **InstanceType**: `t2.micro`
   - **KeyPairName**: `clouddeploy-key`
4. Click **Next -> Next -> Submit** and wait until status shows `CREATE_COMPLETE`.
5. Open the **Outputs** tab and note `PublicIP` and `SSHCommand`.

### Option B: AWS CLI
```bash
aws cloudformation deploy \
  --template-file infrastructure/cloudformation.yaml \
  --stack-name clouddeploy-stack \
  --parameter-overrides \
    KeyPairName=clouddeploy-key \
    AllowedSSHLocation=YOUR_PUBLIC_IP/32 \
    InstanceType=t2.micro
```

---

## Step 3: Upload Project & Run Setup on EC2

1. Set secure permissions on your key file (Linux/macOS or Git Bash):
   ```bash
   chmod 400 clouddeploy-key.pem
   ```
2. Copy the `clouddeploy/` project folder to your EC2 instance:
   ```bash
   scp -i clouddeploy-key.pem -r ./clouddeploy ec2-user@<EC2_PUBLIC_IP>:/opt/clouddeploy
   ```
3. Connect to the EC2 instance via SSH:
   ```bash
   ssh -i clouddeploy-key.pem ec2-user@<EC2_PUBLIC_IP>
   ```
4. Run the setup script inside `/opt/clouddeploy`:
   ```bash
   cd /opt/clouddeploy
   chmod +x deployment/setup.sh deployment/deploy.sh
   sudo ./deployment/setup.sh
   ```

---

## Step 4: Verify Live Deployment

1. Open `http://<EC2_PUBLIC_IP>/` in your browser.
2. Check the live status badge — on EC2 it will detect the EC2 hypervisor signature and display **Deployed on AWS EC2**.
3. Open `http://<EC2_PUBLIC_IP>/health` to verify HTTP `200 OK` JSON telemetry.
4. Test the Contact Form to confirm `POST /api/contact` succeeds.

---

## Step 5: Clean Up After Practical / Viva

To avoid unwanted AWS billing after screenshots and evaluation:
```bash
aws cloudformation delete-stack --stack-name clouddeploy-stack
```
Or delete `clouddeploy-stack` directly from the **AWS CloudFormation Console**.
