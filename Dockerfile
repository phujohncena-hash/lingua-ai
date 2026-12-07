# ==============================================================================
# LinguaAI Unified Production Dockerfile (Render / Cloud Single-Container)
# - Stage 1: Builds Next.js 14 static export (SAME_ORIGIN API + WS + Mobile PWA)
# - Stage 2: Runs FastAPI + Uvicorn serving API, WebSockets, /api/tts & Web UI
#   on a single port (auto-respects Render's $PORT, default 10000)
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
    PORT=10000

WORKDIR /app

# Create non-root runtime user
RUN useradd -m -u 1000 user

# Install production Python backend dependencies (including asyncpg for PostgreSQL/Neon)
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

# Copy backend code (includes gzip-compressed 12,400+ HSK 1-9 dataset) and static frontend
COPY --chown=user:user apps/api/app /app/app
COPY --from=web-builder --chown=user:user /web/out /app/web_dist

RUN mkdir -p /app/data && chown -R user:user /app

USER user

EXPOSE 10000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000} --proxy-headers --forwarded-allow-ips='*'"]
