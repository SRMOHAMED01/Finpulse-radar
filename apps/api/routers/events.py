# ============================================================
# Endpoint /events
# ============================================================
#
# OBJECTIF
# Lister les evenements detectes avec leur correlation et leurs preuves.
#
# CE QUE TU DOIS FAIRE
# 1. Route `GET /events` avec filtres : `ticker`, `date_from`, `date_to`, `sentiment`, `event_type`.
# 2. Ajoute pagination (`limit`, `offset`).
# 3. Chaque resultat inclut : article (titre, url), sentiment, rendements, score, preuves.
# 4. Ajoute l'avertissement 'correlation, pas causalite' dans la reponse.
# 5. Route `GET /events/{event_id}` pour le detail.
#
# VALIDATION (c'est fini quand...)
# `/events?ticker=AAPL&limit=10` renvoie 10 evenements avec leurs sources.
# ============================================================

from fastapi import APIRouter

router = APIRouter(prefix="/events", tags=["events"])


@router.get("")
def list_events(ticker: str | None = None, limit: int = 20, offset: int = 0):
    # TODO
    raise NotImplementedError
