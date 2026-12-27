#!/usr/bin/env bash
# Put one commit of the backend on the Oracle server: upload, build there, start, wait until ready.
# Run on the PC in Git Bash:  ORACLE_HOST=ubuntu@<server> ORACLE_KEY=<key file> bash deploy/oracle/deploy.sh [commit]
# Never resizes or creates anything in the Oracle account (AGENTS.md, "Oracle server").
set -euo pipefail
: "${ORACLE_HOST:?for example ubuntu@<server address>}" "${ORACLE_KEY:?path of the SSH key file}"
commit=$(git rev-parse --verify "${1:-HEAD}^{commit}")
tag=${commit:0:12}
remote() { ssh -i "$ORACLE_KEY" -o BatchMode=yes -o ConnectTimeout=15 -o ServerAliveInterval=30 "$ORACLE_HOST" "$@"; }

echo "uploading $tag"
git archive --format=tar.gz "$commit" Dockerfile .dockerignore requirements-server.txt backend configs data/models \
  data/graph_db docs/reliability docs/reference assets/web/engines deploy/oracle |
  remote "set -e; test -f /opt/anumaan/.env || { echo 'missing /opt/anumaan/.env (see .env.example)'; exit 1; }
          rm -rf /opt/anumaan/build; mkdir -p /opt/anumaan/build; tar -xzf - -C /opt/anumaan/build"

echo "building and starting"
remote "TAG=$tag bash -s" <<'REMOTE'
set -euo pipefail
cd /opt/anumaan
sudo docker build --quiet -t "anumaan:$TAG" build
mkdir -p live/conf
[ -f live/release.env ] && [ "$(cat live/release.env)" != "ANUMAAN_TAG=$TAG" ] && cp live/release.env live/previous.env
cp build/deploy/oracle/compose.yml live/compose.yml
cp build/deploy/oracle/conf/Caddyfile live/conf/Caddyfile
echo "ANUMAAN_TAG=$TAG" > live/release.env
compose() { sudo docker compose -f live/compose.yml --env-file .env --env-file live/release.env "$@" </dev/null; }
compose run --rm --no-deps -T caddy caddy validate --config /etc/caddy/Caddyfile >/dev/null
compose up -d --wait --wait-timeout 300
compose exec -T -w /etc/caddy caddy caddy reload
for _ in $(seq 1 60); do
  compose exec -T api python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/ready', timeout=3)" 2>/dev/null && ready=1 && break
  sleep 2
done
[ "${ready:-}" ] || { echo "not ready; go back with the rollback steps in README.md"; exit 1; }
# keep this release and the previous one, remove older images of ours
keep="$TAG $(sed -n 's/^ANUMAAN_TAG=//p' live/previous.env 2>/dev/null || true)"
for t in $(sudo docker images anumaan --format '{{.Tag}}'); do
  case " $keep " in *" $t "*) ;; *) sudo docker rmi "anumaan:$t" >/dev/null 2>&1 || true ;; esac
done
sudo docker builder prune -f --keep-storage 3GB >/dev/null
compose ps --format 'table {{.Service}}\t{{.Image}}\t{{.Status}}'
REMOTE
echo "done: $tag"
