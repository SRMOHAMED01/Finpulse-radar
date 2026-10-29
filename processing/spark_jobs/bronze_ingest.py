# ============================================================
# Job Bronze : Kafka -> Delta
# ============================================================
#
# OBJECTIF
# Stocker la donnee brute telle qu'elle est arrivee, avec ses metadonnees Kafka.
#
# CE QUE TU DOIS FAIRE
# 1. Lis `news.raw` et `market.raw` avec `readStream` (format kafka).
# 2. Garde le payload brut (string) + topic, partition, offset, timestamp Kafka.
# 3. Ajoute `ingested_at`.
# 4. Ecris en Delta en mode append dans `lakehouse/bronze/news_raw` et `market_raw`.
# 5. Configure un `checkpointLocation` (sinon pas de reprise).
# 6. Ne transforme RIEN : Bronze = copie fidele.
#
# VALIDATION (c'est fini quand...)
# Apres avoir publie 10 messages, la table Bronze contient 10 lignes avec offsets.
#
# INDICES
# - Si tu relances sans checkpoint, tu relis tout et tu dupliques : le checkpoint est vital.
# ============================================================

from processing.spark_jobs.common import get_spark, lakehouse_path


def main():
    spark = get_spark("bronze_ingest")
    # TODO 1 : readStream.format("kafka")...
    # TODO 2 : selectExpr CAST(value AS STRING) + metadonnees
    # TODO 3 : writeStream.format("delta") avec checkpoint
    raise NotImplementedError


if __name__ == "__main__":
    main()
