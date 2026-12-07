# ==============================================================================
# LinguaAI Unified Cloud Dockerfile (Hugging Face Spaces / Render / Northflank)
# - Stage 1: Builds Next.js 14 static export (SAME_ORIGIN API + WS + Mobile PWA)
# - Stage 2: Runs FastAPI + Uvicorn serving API, WebSockets, /api/tts & Web UI
#   on a single port (default 7860 for Hugging Face Spaces, auto-respects $PORT)
# - Runs as non-root UID 1000 (required by Hugging Face Spaces security policy)
# ==============================================================================

FROM node:20-slim AS web-builder

WORKDIR /web

COPY apps/web/package.json apps/web/package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY apps/web ./

# FastAPI serves /api/tts directly in unified cloud mode; remove Next.js API route before static export
RUN rm -rf src/app/api && \
    NEXT_EXPORT=1 \
    NEXT_PUBLIC_API_URL=SAME_ORIGIN \
    NEXT_PUBLIC_WS_URL=SAME_ORIGIN \
    NEXT_TELEMETRY_DISABLED=1 \
    npm run build


FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LINGUAAI_CLOUD=1 \
    LINGUAAI_WEB_DIST=/app/web_dist \
    LOCAL_SQLITE_URL=sqlite+aiosqlite:////app/data/linguaai.db \
    PORT=7860

WORKDIR /app

# Create non-root user (UID 1000 required by Hugging Face Spaces)
RUN useradd -m -u 1000 user

# Install production Python backend dependencies (including asyncpg for Neon PostgreSQL)
RUN pip install --no-cache-dir \
    "fastapi>=0.115.0" \
    "uvicorn[standard]>=0.30.0" \
    "pydantic>=2.9.0" \
    "pydantic-settings>=2.5.0" \
    "email-validator>=2.2.0" \
    "sqlalchemy[asyncio]>=2.0.35" \
    "asyncpg>=0.29.0" \
    "aiosqlite>=0.20.0" \
    "PyJWT>=2.9.0" \
    "bcrypt>=4.2.0" \
    "python-multipart>=0.0.12" \
    "httpx>=0.27.2"

# Copy backend code (includes gzip-compressed 12,407-word HSK 1-9 & Chengyu/BCT dataset) and exported static frontend
COPY --chown=user:user apps/api/app /app/app
COPY --from=web-builder --chown=user:user /web/out /app/web_dist

RUN mkdir -p /app/data && chown -R user:user /app

USER user

EXPOSE 7860

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860} --proxy-headers --forwarded-allow-ips='*'"]
