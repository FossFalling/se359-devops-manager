import sentry_sdk
from fastapi import FastAPI
from fastapi.routing import APIRoute
from starlette.middleware.cors import CORSMiddleware

from app.api.main import api_router
from app.core.config import settings


def custom_generate_unique_id(route: APIRoute) -> str:
    if route.tags:
        return f"{route.tags[0]}-{route.name}"
    return route.name


if settings.SENTRY_DSN and settings.ENVIRONMENT != "local":
    sentry_sdk.init(dsn=str(settings.SENTRY_DSN), enable_tracing=True)

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
)

# Set all CORS enabled origins
if settings.all_cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.all_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(api_router, prefix=settings.API_V1_STR)

# Prometheus metrics — expose /metrics for scraping
from prometheus_fastapi_instrumentator import Instrumentator  # noqa: E402
from app.core.metrics import update_metrics  # noqa: E402
from fastapi import Request  # noqa: E402

@app.middleware("http")
async def update_prometheus_metrics(request: Request, call_next):
    if request.url.path == "/metrics":
        update_metrics()
    return await call_next(request)

Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=True)

