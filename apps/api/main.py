# ============================================================
# API FastAPI - point d'entree
# ============================================================
#
# OBJECTIF
# Exposer les resultats du pipeline via HTTP.
#
# CE QUE TU DOIS FAIRE
# 1. Cree l'application FastAPI et inclus les routers (`events`, `prices`, `search`).
# 2. Ajoute `/health` qui verifie aussi la connexion a la base.
# 3. Ajoute CORS pour le dashboard.
# 4. Ajoute des logs et un identifiant de requete.
# 5. Lance : `uvicorn apps.api.main:app --reload`.
#
# VALIDATION (c'est fini quand...)
# `GET /health` repond `{"status": "ok"}` et `/docs` affiche toutes les routes.
# ============================================================

from fastapi import FastAPI

app = FastAPI(title="FinPulse Radar API")


@app.get("/health")
def health():
    # TODO : verifier aussi Postgres / OpenSearch
    return {"status": "ok"}

# TODO : app.include_router(...) pour events, prices, search
