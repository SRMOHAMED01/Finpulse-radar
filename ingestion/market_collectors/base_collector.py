# ============================================================
# Classe de base d'un collecteur de marche
# ============================================================
#
# OBJECTIF
# Definir un contrat commun pour tous les collecteurs (une API = une classe).
#
# CE QUE TU DOIS FAIRE
# 1. Declare une classe abstraite avec `fetch(tickers, start, end)` qui retourne une liste de dicts.
# 2. Ajoute une methode `normalize(raw)` qui impose le format `market.raw`.
# 3. Ajoute la gestion du rate limit (pause entre appels) et du retry.
# 4. Chaque ligne doit avoir : ticker, ts (UTC), open, high, low, close, volume, currency, source.
#
# VALIDATION (c'est fini quand...)
# Un nouveau collecteur n'a qu'a implementer `fetch` pour fonctionner.
# ============================================================

from abc import ABC, abstractmethod


class BaseCollector(ABC):
    source = "unknown"

    @abstractmethod
    def fetch(self, tickers: list[str], start: str, end: str) -> list[dict]:
        ...

    def normalize(self, raw: dict) -> dict:
        # TODO : retourner ticker, ts, open, high, low, close, volume, currency, source
        raise NotImplementedError
