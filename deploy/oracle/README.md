# Backend on the Oracle server

Live address: https://api.midnight-ciphers.in (REST under `/api/v1`, live data at `wss://api.midnight-ciphers.in/ws/v1`, API docs at
`/docs`). Backup: https://maverick-vnrg.onrender.com on Render, branch `render-old`.

One Ubuntu 24.04 ARM server runs two containers: the ANUMAAN API server and Caddy, which adds HTTPS. The website stays on
Vercel. The server is exactly at Oracle's free limit: read "Oracle server" in the root `AGENTS.md` first.

## First time
1. Docker Engine from Docker's own packages: https://docs.docker.com/engine/install/ubuntu/
2. Ports 80 and 443 open in the Oracle Security List and in the server's firewall. Port 8000 stays closed.
3. A DNS A record for the backend's name that points to the server.
4. `/opt/anumaan` owned by the login user, with `.env` made from `.env.example` (`chmod 600`).

## Deploy or update
In Git Bash on the PC. The server address and key are never committed.
```bash
ORACLE_HOST=ubuntu@<server> ORACLE_KEY=<key file> bash deploy/oracle/deploy.sh [commit]
```
The API server restarts, so live screens drop for a few seconds and the simulation starts fresh.

## On the server
```bash
cd /opt/anumaan
dc() { sudo docker compose -f live/compose.yml --env-file .env --env-file live/release.env "$@"; }
dc ps                      # state
dc logs --tail 50 api      # or caddy
dc restart api
dc up -d                   # after a change in .env
```

## Go back to the previous release
```bash
cp live/previous.env live/release.env && dc up -d
```

## Checks
`https://<name>/health` answers when the server runs, `https://<name>/ready` when every engine is loaded.
