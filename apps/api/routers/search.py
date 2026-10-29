# ============================================================
# Endpoint /search (OpenSearch)
# ============================================================
#
# OBJECTIF
# Chercher dans le texte des articles.
#
# CE QUE TU DOIS FAIRE
# 1. Cree l'index `news` avec un mapping (title, body, ticker, sentiment, published_at).
# 2. Ecris le script d'indexation depuis Silver.
# 3. Route `GET /search?q=...` avec filtres ticker et dates.
# 4. Retourne des extraits surlignes (highlight).
#
# VALIDATION (c'est fini quand...)
# `/search?q=resultats` renvoie des articles pertinents en moins de 500 ms.
# ============================================================

from fastapi import APIRouter

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
def search(q: str, ticker: str | None = None, limit: int = 10):
    # TODO : opensearch-py
    raise NotImplementedError
