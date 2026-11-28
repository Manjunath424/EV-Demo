from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import get_settings
from app.db import init_db
from app.security_headers import SecurityHeadersMiddleware
from app.rate_limit import rate_limit_middleware

from app.routers.health import router as health_router
from app.routers.dashboard import router as dashboard_router
from app.routers.planner import router as planner_router
from app.routers.insights import router as insights_router
from app.routers.stations import router as stations_router

settings = get_settings()

# Resolve these relative to the project root (two levels up from this
# file: app/main.py -> app/ -> project root), so the app finds its
# static/ and templates/ folders no matter what directory `uvicorn`
# was launched from.
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="ChargeWise",
    description="EV Battery and Charging Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url=None,
)

app.add_middleware(SecurityHeadersMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

# Rate limiting
app.middleware("http")(rate_limit_middleware)

# API routers
app.include_router(health_router)
app.include_router(dashboard_router)
app.include_router(planner_router)
app.include_router(insights_router)
app.include_router(stations_router)

# Static files
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static",
)

templates = Jinja2Templates(directory=TEMPLATES_DIR)


@app.get("/", tags=["Root"])
async def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request},
    )