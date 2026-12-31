from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from apps.api.repository import table_stats
from apps.api.routers import events, prices, search

app = FastAPI(title="FinPulse Radar API")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(events.router)
app.include_router(prices.router)
app.include_router(search.router)

DASHBOARD_PATH = Path(__file__).resolve().parent.parent / "dashboard" / "index.html"
app.mount("/dashboard/assets", StaticFiles(directory=DASHBOARD_PATH.parent / "assets"), name="dashboard-assets")


@app.get("/health")
def health():
    stats = table_stats()
    return {"status": "ok", "tables": stats["tables"]}


@app.get("/stats")
def stats():
    return table_stats()


@app.get("/dashboard")
def dashboard():
    if DASHBOARD_PATH.exists():
        return FileResponse(DASHBOARD_PATH)
    return {"detail": "Dashboard not found. Open apps/dashboard/index.html or build the dashboard UI."}
