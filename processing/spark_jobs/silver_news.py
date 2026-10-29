# ============================================================
# Job Silver : articles propres et dedoublonnes
# ============================================================
#
# OBJECTIF
# Transformer les articles Bronze en table Silver fiable.
#
# CE QUE TU DOIS FAIRE
# 1. Parse le JSON du payload avec le schema explicite.
# 2. Convertis les dates en timestamp UTC, nettoie le texte (espaces, HTML residuel).
# 3. Dedoublonne sur `event_id` (garde la version la plus recente).
# 4. Ecris avec `MERGE` Delta sur `event_id` pour rendre l'ecriture idempotente.
# 5. Ajoute un watermark sur `published_at` pour les donnees tardives.
# 6. Envoie les lignes invalides dans une table `silver/quarantine_news`.
#
# VALIDATION (c'est fini quand...)
# Rejouer le meme lot Bronze deux fois ne change pas le nombre de lignes Silver.
# ============================================================

from processing.spark_jobs.common import get_spark, lakehouse_path


def main():
    spark = get_spark("silver_news")
    # TODO 1 : lire bronze/news_raw
    # TODO 2 : from_json + nettoyage
    # TODO 3 : dropDuplicates / row_number sur event_id
    # TODO 4 : DeltaTable.merge(...) vers silver/news
    raise NotImplementedError


if __name__ == "__main__":
    main()
