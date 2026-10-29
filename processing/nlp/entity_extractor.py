# ============================================================
# Detection des entreprises citees
# ============================================================
#
# OBJECTIF
# Trouver quelles entreprises (tickers) sont mentionnees dans un article.
#
# CE QUE TU DOIS FAIRE
# 1. Version simple d'abord : cherche les noms/alias de `ingestion/common/tickers.py` dans le texte.
# 2. Ensuite : ajoute spaCy (`ORG`) pour trouver des organisations hors liste.
# 3. Resous chaque organisation vers un ticker, sinon ignore.
# 4. Retourne la liste des tickers + la phrase ou ils apparaissent (preuve).
# 5. Teste sur 20 articles a la main et note la precision.
#
# VALIDATION (c'est fini quand...)
# Sur 20 articles, les tickers detectes sont corrects au moins 80% du temps.
# ============================================================

def extract_companies(text: str) -> list[dict]:
    # TODO : retourner [{"ticker": "AAPL", "mention": "Apple", "sentence": "..."}]
    raise NotImplementedError
