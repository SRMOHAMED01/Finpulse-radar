# ============================================================
# Job Silver : cours valides
# ============================================================
#
# OBJECTIF
# Obtenir une table de cours propre, sans doublon ni valeur aberrante.
#
# CE QUE TU DOIS FAIRE
# 1. Parse market.raw, convertis `ts` en timestamp UTC.
# 2. Rejette (vers quarantaine) : prix <= 0, high < low, volume < 0.
# 3. Cle de deduplication : (ticker, ts, source).
# 4. MERGE idempotent dans `silver/market_prices`.
# 5. Calcule le rendement simple `close / lag(close) - 1` par ticker.
#
# VALIDATION (c'est fini quand...)
# Pas de doublon (ticker, ts) et les lignes aberrantes sont en quarantaine.
# ============================================================

from processing.spark_jobs.common import get_spark, lakehouse_path


def main():
    spark = get_spark("silver_market")
    # TODO 1 : lire bronze/market_raw
    # TODO 2 : valider + quarantaine
    # TODO 3 : MERGE sur (ticker, ts, source)
    # TODO 4 : rendement avec Window.partitionBy("ticker").orderBy("ts")
    raise NotImplementedError


if __name__ == "__main__":
    main()
