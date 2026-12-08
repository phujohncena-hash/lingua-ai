from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator
import logging
import os
import sys
import time
from urllib.parse import quote

import httpx
from fastapi import FastAPI, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.redis import cache_store
from app.seeds.run_seed import ensure_database_seeded

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

_TTS_PROXY_CACHE: dict[str, bytes] = {}
_TTS_MAX_CACHE = 400


def _resolve_web_dist_dir() -> Path | None:
    """Resolve bundled Next.js static export directory when running as portable EXE or unified server."""
    env_dir = os.environ.get("LINGUAAI_WEB_DIST", "").strip()
    if env_dir:
        candidate = Path(env_dir)
        if candidate.is_dir() and (candidate / "index.html").is_file():
            return candidate

    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        bundled = Path(sys._MEIPASS) / "web_dist"
        if bundled.is_dir() and (bundled / "index.html").is_file():
            return bundled

    container_default = Path("/app/web_dist")
    if container_default.is_dir() and (container_default / "index.html").is_file():
        return container_default

    return None


WEB_DIST_DIR = _resolve_web_dist_dir()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Starting %s Backend API...", settings.APP_NAME)
    await cache_store.initialize()
    await ensure_database_seeded()
    yield
    logger.info("Shutting down %s Backend API...", settings.APP_NAME)


app = FastAPI(
    title="LinguaAI – Adaptive Language Learning & Real-Time Voice Tutor API",
    version="1.0.0",
    description=(
        "Production-grade Backend API for LinguaAI supporting English (CEFR A1-C2, TOEIC, IELTS) "
        "and Chinese Mandarin (Pinyin & Tone Sandhi, HSK 3.0 9-Band vs HSK 2.0 6-Level, HSKK)."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:7860",
        "http://127.0.0.1:7860",
        settings.FRONTEND_URL,
    ],
    allow_origin_regex=r"https://.*\.(hf\.space|onrender\.com|northflank\.app)",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_and_timing_middleware(
    request: Request, call_next
) -> Response:
    start_ns = time.perf_counter_ns()
    response: Response = await call_next(request)
    elapsed_ms = round((time.perf_counter_ns() - start_ns) / 1_000_000, 2)
    response.headers["X-Process-Time-Ms"] = str(elapsed_ms)
    response.headers["X-Content-Type-Options"] = "nosniff"
    if os.environ.get("SPACE_ID") or settings.ALLOW_IFRAME_EMBED:
        response.headers["Content-Security-Policy"] = (
            "frame-ancestors 'self' https://huggingface.co https://*.hf.space"
        )
    else:
        response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/api/tts", tags=["Portable TTS"])
async def portable_tts_endpoint(
    text: str = Query(..., min_length=1, max_length=300),
    lang: str = Query("zh", pattern="^(en|zh)$"),
) -> Response:
    """Same-origin TTS proxy used by the standalone portable EXE (Google TTS + Youdao Chinese fallback)."""
    clean_text = text.strip()[:300]
    cache_key = f"{lang}:{clean_text}"
    if cache_key in _TTS_PROXY_CACHE:
        return Response(
            content=_TTS_PROXY_CACHE[cache_key],
            media_type="audio/mpeg",
            headers={"Cache-Control": "public, max-age=604800, immutable"},
        )

    target_lang = "zh-CN" if lang == "zh" else "en-US"
    google_url = f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl={target_lang}&q={quote(clean_text)}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept": "audio/mpeg,audio/*;q=0.9,*/*;q=0.5",
    }

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(google_url, headers=headers)
            if resp.status_code == 200 and len(resp.content) > 0:
                if len(_TTS_PROXY_CACHE) >= _TTS_MAX_CACHE:
                    _TTS_PROXY_CACHE.pop(next(iter(_TTS_PROXY_CACHE)))
                _TTS_PROXY_CACHE[cache_key] = resp.content
                return Response(
                    content=resp.content,
                    media_type="audio/mpeg",
                    headers={"Cache-Control": "public, max-age=604800, immutable"},
                )

            if lang == "zh" and len(clean_text) <= 120:
                youdao_url = f"https://dict.youdao.com/dictvoice?audio={quote(clean_text)}&le=zh"
                yd = await client.get(youdao_url, headers=headers)
                if yd.status_code == 200 and len(yd.content) > 0:
                    if len(_TTS_PROXY_CACHE) >= _TTS_MAX_CACHE:
                        _TTS_PROXY_CACHE.pop(next(iter(_TTS_PROXY_CACHE)))
                    _TTS_PROXY_CACHE[cache_key] = yd.content
                    return Response(
                        content=yd.content,
                        media_type="audio/mpeg",
                        headers={"Cache-Control": "public, max-age=604800, immutable"},
                    )
    except Exception as exc:
        logger.debug("TTS upstream unavailable: %s", exc)

    return Response(content=b"", media_type="text/plain", status_code=502)


if WEB_DIST_DIR is not None:
    next_static_dir = WEB_DIST_DIR / "_next"
    if next_static_dir.is_dir():
        app.mount(
            "/_next",
            StaticFiles(directory=str(next_static_dir)),
            name="next-static",
        )

    @app.get("/", include_in_schema=False)
    async def serve_spa_root() -> FileResponse:
        return FileResponse(str(WEB_DIST_DIR / "index.html"))

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa_routes(full_path: str) -> Response:
        # Never swallow API / OpenAPI routes
        if full_path.startswith(("api/", "docs", "redoc", "openapi.json")):
            return Response(status_code=404)

        rel = full_path.strip("/")
        base_resolved = WEB_DIST_DIR.resolve()

        # 1. Exact static file (e.g. favicon.ico, *.txt, *.png, *.js)
        direct_file = (WEB_DIST_DIR / rel).resolve()
        if str(direct_file).startswith(str(base_resolved)) and direct_file.is_file():
            return FileResponse(str(direct_file))

        # 2. Trailing-slash Next.js exported page (e.g. speaking/index.html)
        dir_index = (WEB_DIST_DIR / rel / "index.html").resolve()
        if str(dir_index).startswith(str(base_resolved)) and dir_index.is_file():
            return FileResponse(str(dir_index))

        # 3. Direct .html page (e.g. speaking.html)
        html_file = (WEB_DIST_DIR / f"{rel}.html").resolve()
        if str(html_file).startswith(str(base_resolved)) and html_file.is_file():
            return FileResponse(str(html_file))

        # 4. Fallback to app shell index.html
        return FileResponse(str(WEB_DIST_DIR / "index.html"))
else:
    @app.get("/", tags=["Root"])
    async def root() -> dict[str, str]:
        return {
            "service": "LinguaAI Backend API",
            "version": "1.0.0",
            "docs_url": "/docs",
            "health_url": f"{settings.API_V1_STR}/health",
        }
