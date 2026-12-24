# ANUMAAN API server image (Render or any container host). The web app is deployed separately (Vercel, D30), so the
# image holds only the Python runtime and the files the server reads (whitelist: .dockerignore).
# Layers go from least to most often changed: pinned dependencies (cached until requirements-server.txt changes),
# then models and reference data, then configs, then code.
FROM python:3.13-slim

ENV PYTHONUTF8=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    ANUMAAN_LLM_PROVIDER=none \
    ANUMAAN_VAR_DIR=/app/var

WORKDIR /app
RUN useradd --create-home --uid 10001 anumaan

COPY requirements-server.txt .
RUN pip install -r requirements-server.txt

COPY assets/web/engines/ assets/web/engines/
COPY data/models/ data/models/
COPY data/graph_db/ data/graph_db/
COPY docs/reliability/ docs/reliability/
COPY docs/reference/ docs/reference/
COPY configs/ configs/
COPY backend/ backend/

RUN mkdir -p /app/var && chown -R anumaan /app/var
USER anumaan
# read the manuals once here: on 0.1 CPU the first copilot question would otherwise wait for it
RUN python -c "from backend.knowledge.manual_index import manual_index; assert manual_index().docs"

EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn backend.server.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
