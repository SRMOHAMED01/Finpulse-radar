# ============================================================
# Collecteur de cours OHLCV
# ============================================================
#
# OBJECTIF
# Recuperer les prix d'une API financiere autorisee pour ton univers d'entreprises.
#
# CE QUE TU DOIS FAIRE
# 1. Choisis UNE API (verifie ses conditions d'utilisation et ses limites).
# 2. Herite de `BaseCollector` et implemente `fetch`.
# 3. Recupere des bougies 1 minute ou 5 minutes (ou 1 jour si l'API est limitee).
# 4. Valide chaque ligne : high >= low, prix > 0, volume >= 0.
# 5. Sauvegarde en JSON (semaine 1), puis publie sur Kafka `market.raw` (semaine 3).
#
# VALIDATION (c'est fini quand...)
# Les cours de 5 tickers sur 5 jours sont sauvegardes sans valeur aberrante.
#
# INDICES
# - La cle d'API vient de `.env` (MARKET_API_KEY), jamais du code.
# ============================================================

from ingestion.market_collectors.base_collector import BaseCollector


class PricesCollector(BaseCollector):
    source = "TODO_nom_api"

    def fetch(self, tickers, start, end):
        # TODO 1 : appeler l'API
        # TODO 2 : normaliser chaque ligne
        # TODO 3 : valider les prix
        raise NotImplementedError


if __name__ == "__main__":
    # TODO : tester avec 2-3 tickers
    pass
