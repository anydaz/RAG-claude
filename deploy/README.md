# Deploying to the dalang.io VPS

The VPS has no dedicated IP. dalang.io forwards only port 80, through the free
subdomain `https://<name>.svc.dalang.io`. TLS is handled on their side.
nginx listens on port 80 and splits traffic:

| Public path | Goes to | Process |
|---|---|---|
| `/api/*` | `127.0.0.1:8000` (prefix stripped) | `rag-backend` (uvicorn, 1 worker, `MemoryMax=512M`) |
| `/*` | `127.0.0.1:3000` | `rag-ui` (`node server.js`, `MemoryMax=384M`) |

The browser calls the backend on the same origin (`NEXT_PUBLIC_API_URL=<PUBLIC_URL>/api`), so CORS doesn't apply.
`/api/ingest` returns 403 from outside. To re-index, run `curl -X POST http://127.0.0.1:8000/ingest` on the VPS.

## 1. Remote access (one-time, from the dalang.io web terminal)

```bash
curl -fsSL https://tailscale.com/install.sh | sh
tailscale up            # open the printed URL and log in to the same tailnet as your machine
tailscale ip -4         # the address to SSH to
```

Add the deployer's public key to `/root/.ssh/authorized_keys`, then connect with `ssh root@<tailscale-ip>`.

## 2. Server setup (one-time, as root)

Debian/Ubuntu. You need Python 3.10 or newer and Node 20 or newer (Next 16).

```bash
apt update && apt install -y git nginx python3-venv curl
curl -fsSL https://deb.nodesource.com/setup_22.x | bash - && apt install -y nodejs
useradd --system --home /opt/rag-claude --shell /usr/sbin/nologin rag
git clone https://github.com/anydaz/RAG-claude.git /opt/rag-claude
cp /opt/rag-claude/backend/.env.example /opt/rag-claude/backend/.env   # set DEEPSEEK_API_KEY
# Optional, for the calendar feature: copy credentials.json and token.json into /opt/rag-claude/backend/
chmod 600 /opt/rag-claude/backend/.env
```

## 3. Deploy and update

```bash
cd /opt/rag-claude && git pull
PUBLIC_URL=https://<name>.svc.dalang.io ./deploy/deploy.sh
```

The script creates a fresh venv, runs `npm ci` and builds the UI, installs the systemd units and the nginx site, restarts everything, checks `/api/health`, and prints the top RSS processes.

## 4. Verify

- `curl http://127.0.0.1/api/health`
- Open the subdomain and ask "Where did Andy study?" and "What's Andy's work history?"
- Memory: `ps -eo rss,cmd --sort=-rss | head`, `systemctl status rag-backend rag-ui` (look at the `Memory:` line), `free -m`
- Logs: `journalctl -u rag-backend -u rag-ui -f`

## 5. Rollback

The old setup is stopped, not deleted. Before the first deploy, record how it ran
(`ps aux`, `systemctl list-units --type=service`, `pm2 ls`, `docker ps`) and back up its directory, venv and `.env`.

- **Code rollback:**
  ```bash
  cd /opt/rag-claude && git checkout <previous-sha>
  PUBLIC_URL=... ./deploy/deploy.sh
  ```
- **Full rollback to the old setup:**
  ```bash
  systemctl disable --now rag-backend rag-ui
  rm /etc/nginx/sites-enabled/rag-claude
  ```
  Then restore the backed-up nginx config and restart the old services the way they were recorded.
