#!/usr/bin/env bash
# First-time setup script for CloudDeploy on AWS EC2 (Amazon Linux 2023 / Ubuntu)
set -euo pipefail

APP_DIR="/opt/clouddeploy"
VENV_DIR="${APP_DIR}/venv"

echo "=== [1/6] Installing OS packages ==="
if command -v dnf >/dev/null 2>&1; then
  sudo dnf update -y
  sudo dnf install -y python3 python3-pip nginx
elif command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update -y
  sudo apt-get install -y python3 python3-venv python3-pip nginx
fi

echo "=== [2/6] Creating Python virtual environment ==="
cd "${APP_DIR}"
python3 -m venv "${VENV_DIR}"
"${VENV_DIR}/bin/pip" install --upgrade pip
"${VENV_DIR}/bin/pip" install -r "${APP_DIR}/requirements.txt"

echo "=== [3/6] Creating production .env if missing ==="
if [ ! -f "${APP_DIR}/.env" ]; then
  SECRET_VAL="$("${VENV_DIR}/bin/python" -c 'import secrets; print(secrets.token_hex(32))')"
  cat > "${APP_DIR}/.env" <<EOF
APP_NAME=CloudDeploy
FLASK_ENV=production
FLASK_DEBUG=false
SECRET_KEY=${SECRET_VAL}
HOST=127.0.0.1
PORT=8000
DEPLOYMENT_ENV=auto
AWS_REGION=ap-south-1
EOF
  chmod 600 "${APP_DIR}/.env"
fi

echo "=== [4/6] Setting up writable instance directory ==="
mkdir -p "${APP_DIR}/instance"

echo "=== [5/6] Configuring systemd Gunicorn service ==="
sudo cp "${APP_DIR}/deployment/gunicorn.service" /etc/systemd/system/clouddeploy.service
sudo systemctl daemon-reload
sudo systemctl enable clouddeploy.service
sudo systemctl restart clouddeploy.service

echo "=== [6/6] Configuring Nginx reverse proxy on Port 80 ==="
sudo tee /etc/nginx/conf.d/clouddeploy.conf >/dev/null <<'EOF'
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF

# Remove default site on Ubuntu if present
if [ -f /etc/nginx/sites-enabled/default ]; then
  sudo rm -f /etc/nginx/sites-enabled/default
fi

sudo nginx -t
sudo systemctl enable nginx
sudo systemctl restart nginx

echo "=== CloudDeploy setup complete! ==="
sudo systemctl status clouddeploy.service --no-pager || true
