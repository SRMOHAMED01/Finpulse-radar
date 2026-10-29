from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apps.api.routers import events, prices, search

app = FastAPI(title="FinPulse Radar API")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(events.router)
app.include_router(prices.router)
app.include_router(search.router)


@app.get("/health")
def health():
    return {"status": "ok"}
