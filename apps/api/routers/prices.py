# ============================================================
# Endpoint /prices
# ============================================================
#
# OBJECTIF
# Exposer l'historique des cours et les rendements.
#
# CE QUE TU DOIS FAIRE
# 1. Route `GET /prices/{ticker}` avec `start`, `end`, `interval`.
# 2. Valide les parametres (dates, ticker connu).
# 3. Retourne OHLCV + rendement.
#
# VALIDATION (c'est fini quand...)
# `/prices/AAPL?start=2026-10-01` renvoie les bougies attendues.
# ============================================================

from fastapi import APIRouter

router = APIRouter(prefix="/prices", tags=["prices"])


@router.get("/{ticker}")
def get_prices(ticker: str, start: str | None = None, end: str | None = None):
    # TODO
    raise NotImplementedError
