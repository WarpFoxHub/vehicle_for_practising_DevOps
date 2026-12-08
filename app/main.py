"""HTTP API: password checker plus operational endpoints for DevOps practice."""
import asyncio
import logging
import time
from contextlib import asynccontextmanager
from typing import Literal

import uvicorn
from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel

from app.config import load_settings
from app.logging_setup import setup_logging
from app.metrics import LATENCY, PASSWORD_CHECKS, REQUESTS
from app.password import check_password

logger = logging.getLogger("app")

MAX_SLOW_SECONDS = 5


class CheckRequest(BaseModel):
    password: str


class CheckResponse(BaseModel):
    score: int
    label: Literal["weak", "medium", "strong"]
    reasons: list[str]


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.started_at = time.monotonic()
    logger.info("starting")
    yield
    # Uvicorn runs this after SIGTERM, once in-flight requests have finished.
    logger.info("shutting down")


def create_app() -> FastAPI:
    settings = load_settings()
    setup_logging(settings.log_level)
    app = FastAPI(title="Password checker", lifespan=lifespan)

    @app.middleware("http")
    async def observe(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        elapsed = time.perf_counter() - start

        # Use the route template (e.g. "/check"), not the raw URL, so random
        # URLs from scanners cannot create unlimited metric series.
        route = request.scope.get("route")
        path = route.path if route else "unmatched"

        REQUESTS.labels(request.method, path, response.status_code).inc()
        LATENCY.labels(path).observe(elapsed)
        logger.info("request", extra={"path": request.url.path,
                                      "status": response.status_code})
        return response

    @app.post("/check", response_model=CheckResponse)
    def check(body: CheckRequest):
        result = check_password(body.password)
        PASSWORD_CHECKS.labels(label=result["label"]).inc()
        return result

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    @app.get("/readyz")
    def readyz():
        elapsed = time.monotonic() - app.state.started_at
        if elapsed < settings.startup_delay_seconds:
            return JSONResponse({"status": "starting"}, status_code=503)
        return {"status": "ready"}

    @app.get("/version")
    def version():
        return {"version": settings.app_version, "commit": settings.git_sha}

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

    @app.get("/slow")
    async def slow(seconds: float = Query(1, ge=0)):
        seconds = min(seconds, MAX_SLOW_SECONDS)
        await asyncio.sleep(seconds)  # async sleep: other requests are not blocked
        return {"slept_seconds": seconds}

    @app.get("/error")
    def error():
        return JSONResponse({"error": "intentional error"}, status_code=500)

    return app


app = create_app()


if __name__ == "__main__":
    # host 0.0.0.0 so the server is reachable from outside a container later.
    # log_config=None keeps uvicorn's own logs going through our JSON handler.
    uvicorn.run(app, host="0.0.0.0", port=load_settings().port,
                log_config=None, access_log=False)
