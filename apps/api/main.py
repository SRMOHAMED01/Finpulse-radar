from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.api.repository import read_table
from apps.api.routers import events, prices, search

app = FastAPI(title="FinPulse Radar API")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(events.router)
app.include_router(prices.router)
app.include_router(search.router)


@app.get("/health")
def health():
    silver_news = read_table("silver", "news.jsonl")
    silver_market = read_table("silver", "market_prices.jsonl")
    gold = read_table("gold", "news_market_correlation.jsonl")
    return {
        "status": "ok",
        "tables": {
            "silver_news": len(silver_news),
            "silver_market": len(silver_market),
            "gold_correlations": len(gold),
        },
    }
