import structlog
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import settings
from app.database import Base, sync_engine
from app.scheduler.jobs import ingestion_job, staleness_job, archival_job
from app.routes import auth, swap, rates, history, watchlist, admin, health

# ── Structured logging setup ──────────────────────────────────────────────────
structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.add_log_level,
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.BoundLogger,
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
)
logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
logger = structlog.get_logger(__name__)


# ── DB table creation ─────────────────────────────────────────────────────────
def init_db():
    """Create all tables using sync engine (safe at startup)."""
    from app.models import Exchange, TokenPair, RateSnapshot, User, UserSession, SearchHistory, Watchlist
    Base.metadata.create_all(bind=sync_engine)
    logger.info("db_tables_created")


# ── App lifespan ──────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("swaplens_starting", env=settings.APP_ENV)
    init_db()

    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(
        ingestion_job, "interval",
        seconds=settings.INGESTION_INTERVAL_SECONDS,
        id="ingestion", misfire_grace_time=10,
    )
    scheduler.add_job(
        staleness_job, "interval",
        seconds=settings.INGESTION_INTERVAL_SECONDS,
        id="staleness", misfire_grace_time=10,
    )
    scheduler.add_job(
        archival_job, "cron",
        hour=2, minute=0,  # Run at 02:00 UTC daily
        id="archival",
    )
    scheduler.start()
    app.state.scheduler = scheduler
    logger.info("scheduler_started", interval_seconds=settings.INGESTION_INTERVAL_SECONDS)

    # Run first ingestion immediately on startup
    await ingestion_job()

    yield

    # Shutdown
    scheduler.shutdown(wait=False)
    logger.info("swaplens_shutdown")


# ── FastAPI app ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="SwapLens — DEX Aggregator API",
    description="Real-time DEX rate aggregation with optimal route computation.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
origins = [o.strip() for o in settings.CORS_ORIGINS.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
API_PREFIX = "/api"
app.include_router(auth.router,      prefix=API_PREFIX)
app.include_router(swap.router,      prefix=API_PREFIX)
app.include_router(rates.router,     prefix=API_PREFIX)
app.include_router(history.router,   prefix=API_PREFIX)
app.include_router(watchlist.router, prefix=API_PREFIX)
app.include_router(admin.router,     prefix=API_PREFIX)
app.include_router(health.router,    prefix=API_PREFIX)


@app.get("/", tags=["Root"])
async def root():
    return {
        "app": "SwapLens",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }
