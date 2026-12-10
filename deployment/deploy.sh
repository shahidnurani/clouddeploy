#!/usr/bin/env bash
# Zero-downtime update & redeploy script for CloudDeploy on EC2
set -euo pipefail

APP_DIR="/opt/clouddeploy"
VENV_DIR="${APP_DIR}/venv"

cd "${APP_DIR}"

echo "=== Updating Python dependencies ==="
"${VENV_DIR}/bin/pip" install -r "${APP_DIR}/requirements.txt"

echo "=== Restarting CloudDeploy Gunicorn service ==="
sudo systemctl restart clouddeploy.service
sudo systemctl reload nginx

echo "=== Verifying local health endpoint ==="
sleep 2
curl -fsS http://127.0.0.1:8000/health
echo ""
echo "=== Deployment refresh complete ==="
