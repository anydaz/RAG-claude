#!/usr/bin/env bash
# Build and (re)start the app from the current checkout.
# Run as root from /opt/rag-claude:  PUBLIC_URL=https://<name>.svc.dalang.io ./deploy/deploy.sh
set -euo pipefail

APP_DIR=/opt/rag-claude
: "${PUBLIC_URL:?set PUBLIC_URL, e.g. https://<name>.svc.dalang.io}"
cd "$APP_DIR"

echo "== backend: fresh venv"
rm -rf backend/venv
python3 -m venv backend/venv
backend/venv/bin/pip install --quiet --no-cache-dir -r backend/requirements.txt

echo "== ui: build with NEXT_PUBLIC_API_URL=$PUBLIC_URL/api"
cd ui
npm ci --no-audit --no-fund
NEXT_PUBLIC_API_URL="$PUBLIC_URL/api" npm run build
cd "$APP_DIR"

chown -R rag:rag "$APP_DIR"

echo "== services"
cp deploy/rag-backend.service deploy/rag-ui.service /etc/systemd/system/
mkdir -p /etc/nginx/default-site.d  # locations added by other apps, see nginx.conf
cp deploy/nginx.conf /etc/nginx/sites-available/rag-claude
ln -sf /etc/nginx/sites-available/rag-claude /etc/nginx/sites-enabled/rag-claude
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl daemon-reload
systemctl enable --now rag-backend rag-ui
systemctl restart rag-backend rag-ui
systemctl reload nginx

echo "== health"
for _ in $(seq 1 30); do
  curl -fsS http://127.0.0.1/api/health && echo && break
  sleep 2
done
ps -eo rss,cmd --sort=-rss | head -8
