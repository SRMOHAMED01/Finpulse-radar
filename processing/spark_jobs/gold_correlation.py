# ============================================================
# Job Gold : table de correlation news <-> cours
# ============================================================
#
# OBJECTIF
# Produire la table finale qui rapproche chaque evenement des mouvements de prix.
#
# CE QUE TU DOIS FAIRE
# 1. Lis `silver/news_enriched` (entreprise, sentiment, evenement) et `silver/market_prices`.
# 2. Joins par ticker : pour chaque article, prends le prix a `published_at`.
# 3. Calcule les rendements apres 5 min, 1 h, 1 jour (fonctions de `correlation_engine/windows.py`).
# 4. Ajoute le z-score de volume (`anomalies.py`).
# 5. Calcule le score de pertinence (`scoring.py`).
# 6. Garde les preuves : `article_event_id`, `price_ts_start`, `price_ts_end`, `transform_version`.
# 7. Ecris `gold/news_market_correlation` en Delta.
#
# VALIDATION (c'est fini quand...)
# Pour un article donne, je retrouve entreprise, sentiment, rendements et les lignes sources exactes.
#
# INDICES
# - Traçabilite = chaque ligne Gold pointe vers ses lignes Silver.
# ============================================================

from processing.spark_jobs.common import get_spark, lakehouse_path

TRANSFORM_VERSION = "0.1.0"


def main():
    spark = get_spark("gold_correlation")
    # TODO 1 : lire silver news + prix
    # TODO 2 : jointure par ticker et fenetre de temps
    # TODO 3 : rendements, z-score, score
    # TODO 4 : ecrire gold avec TRANSFORM_VERSION
    raise NotImplementedError


if __name__ == "__main__":
    main()
