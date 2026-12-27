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

## Restart
Docker starts both containers again after a crash or a server restart (tested 27 Dec 2026: ready after 36 s).
```bash
dc restart api             # the backend hangs or answers strangely
dc up -d                   # .env was changed
sudo reboot                # after system updates, or when nothing else helps
```
When SSH does not answer either: Oracle console, Compute, Instances, the instance, Reboot. No cron job is needed: this
server never sleeps.

## Space
```bash
df -h /                    # whole disk
sudo docker system df      # images and build cache
sudo docker builder prune -f       # safe: only makes the next build slower
```
Never run `docker system prune --volumes` or `docker compose down -v`: the volumes hold the certificates, work orders and
recordings. What limits growth: container logs (3 files of 10 MB each), two releases kept by `deploy.sh`, 3 GB of build
cache. Recordings of sorties are not deleted by themselves (`/var/lib/docker/volumes/anumaan_var/_data/recordings`).

## Never a bill
The account is Pay As You Go, so these quota rules block anything above the free amounts. Oracle console, Governance &
Administration, Quota Policies, Create Quota, in the root compartment
(https://docs.oracle.com/en-us/iaas/Content/Quotas/Concepts/resourcequotas.htm):
```
zero compute-core quotas in tenancy
set compute-core quota standard-a1-core-count to 2 in tenancy
zero compute-memory quotas in tenancy
set compute-memory quota standard-a1-memory-count to 12 in tenancy
set block-storage quota total-storage-gb to 200 in tenancy
```
They cover servers and disks only, so keep the budget email alert as well.

Outbound data is free up to 10 TB a month and grows with visitors. The API server counts what it sends and stops serving at
`ANUMAAN_MONTHLY_DATA_LIMIT_GB` (5000 in `compose.yml`) until the next month (UTC); visitors then get the backup server. The
total so far is in `https://<name>/health` under `data`. It is stored in the `var` volume: do not delete it.
