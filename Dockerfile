# syntax=docker/dockerfile:1
# ANUMAAN API server image (Render or any container host; amd64 and arm64). The web app is deployed separately (Vercel,
# D30), so the image holds only Python, the packages and the files the server reads (whitelist: .dockerignore).
#
# How it is built, and why (DECISIONS_2 D101; https://docs.docker.com/build/building/best-practices/):
#   - Each part has its own stage that sees only what it needs, and stages build in parallel.
#   - The final image is made of COPY --link layers only. A linked layer does not depend on the ones before it, so changing a
#     config does not rebuild the code, and a new base image does not rebuild the packages.
#   - Layers go from rarely to often changed. A code change rebuilds and uploads about 7 MB.
# --chown needs numbers with --link (names cannot be looked up in an independent layer): 10001 is the user made below.

# Exact version AND digest: the same base everywhere. Dependabot proposes updates (.github/dependabot.yml), because a
# pinned digest gets no security fixes by itself.
FROM python:3.13.18-slim-trixie@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f AS base
# One maths thread: the matrices are tiny, and one thread per core only makes the cores wait for each other
# (measured on 16 cores: 90 to 890 % CPU without this, a steady 33 % with it, and the same work done).
ENV PYTHONUTF8=1 \
    PYTHONUNBUFFERED=1 \
    OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    PATH=/opt/venv/bin:$PATH
WORKDIR /app

# ---- packages: rebuilt only when requirements-server.txt changes ----------------------------------------------------
FROM base AS packages
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv
# compiled now: the server's user cannot write there, and a small CPU should not compile at every start
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never VIRTUAL_ENV=/opt/venv
COPY requirements-server.txt .
# The cache mount only saves downloads on a machine that builds again; fresh CI builders start without it.
# The libraries' own tests (about a fifth of the packages) are never run here.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv venv /opt/venv && uv pip install -r requirements-server.txt \
    && find /opt/venv -type d -name tests -prune -exec rm -rf {} +

# ---- search index of the manuals: minutes on a small CPU, so it is made here ----------------------------------------
# Sees only the manuals and the code that reads them. Any other change leaves it cached.
FROM base AS manuals
ENV ANUMAAN_VAR_DIR=/app/var
COPY --link --from=packages /opt/venv /opt/venv
COPY docs/reference/ docs/reference/
COPY configs/knowledge/ configs/knowledge/
COPY backend/runtime/paths.py backend/runtime/
COPY backend/knowledge/manual_index.py backend/knowledge/
RUN python -c "from backend.knowledge.manual_index import manual_index; assert manual_index().docs"

# ---- our code, compiled ---------------------------------------------------------------------------------------------
FROM base AS code
COPY backend/ backend/
# checked by content never, by date never: the files in the image do not change after this
RUN python -m compileall -q --invalidation-mode unchecked-hash backend

# ---- calibrated engines: a fixed calculation, minutes on a small CPU, so it is made here (D108) ----------------------
FROM base AS calibration
ENV ANUMAAN_PREPARED_DIR=/prepared ANUMAAN_VAR_DIR=/tmp/var ANUMAAN_LLM_PROVIDER=none
COPY --link --from=packages /opt/venv /opt/venv
COPY --link docs/reliability/ /app/docs/reliability/
COPY --link data/models/ /app/data/models/
COPY --link configs/ /app/configs/
COPY --link --from=code /app/backend/ /app/backend/
RUN python -m backend.runtime.prepared && test "$(ls /prepared | wc -l)" -ge 5

# ---- server ---------------------------------------------------------------------------------------------------------
FROM base
ENV ANUMAAN_LLM_PROVIDER=none \
    ANUMAAN_PREPARED_DIR=/app/prepared \
    ANUMAAN_VAR_DIR=/app/var
RUN useradd --no-create-home --uid 10001 anumaan && install -d -o 10001 -g 10001 /app/var
COPY --link --from=packages /opt/venv /opt/venv
COPY --link assets/web/engines/ /app/assets/web/engines/
COPY --link docs/reference/ /app/docs/reference/
COPY --link docs/reliability/ /app/docs/reliability/
COPY --link data/graph_db/ /app/data/graph_db/
COPY --link --from=manuals --chown=10001:10001 /app/var/rag/ /app/var/rag/
COPY --link data/models/ /app/data/models/
COPY --link configs/ /app/configs/
COPY --link --from=code /app/backend/ /app/backend/
# owned by root: the server only reads them
COPY --link --from=calibration /prepared/ /app/prepared/
USER 10001

EXPOSE 8000
# /health answers as soon as the server runs; /ready when every engine is loaded or calibrated
HEALTHCHECK --interval=30s --timeout=5s --start-period=5m --start-interval=5s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen(f\"http://127.0.0.1:{os.environ.get('PORT', '8000')}/health\", timeout=4)"]
# exec: the server itself is process 1 and gets the stop signal, so it can shut down cleanly
CMD ["sh", "-c", "exec uvicorn backend.server.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
