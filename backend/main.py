import uvicorn
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from contextlib import asynccontextmanager

from config import settings
from app.database import get_sync_session
from app.scheduler.jobs import fetch_dex_rates_job
from app.routes import auth, swap, rates, user, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start scheduler
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        fetch_dex_rates_job, 
        'interval', 
        seconds=settings.RATE_FETCH_INTERVAL_SECONDS,
        id="dex_rate_fetch"
    )
    scheduler.start()
    
    # Run immediate fetch
    await fetch_dex_rates_job()
    
    yield
    
    scheduler.shutdown()

app = FastAPI(
    title="DEX Aggregator Platform",
    description="Optimal Crypto Swap Routing & Arbitrage Engine",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.CORS_ORIGINS],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(swap.router, prefix="/api/swap", tags=["Swap"])
app.include_router(rates.router, prefix="/api/rates", tags=["Rates"])
app.include_router(user.router, prefix="/api/user", tags=["User"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "DEX Aggregator", "version": "2.0.0"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
