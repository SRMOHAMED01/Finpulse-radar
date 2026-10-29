# ============================================================
# Session Spark + Delta partagee
# ============================================================
#
# OBJECTIF
# Un seul endroit pour creer la SparkSession configuree pour Delta Lake.
#
# CE QUE TU DOIS FAIRE
# 1. Cree `get_spark(app_name)` avec les extensions Delta.
# 2. Ajoute le package Kafka (`spark-sql-kafka`) pour lire les topics.
# 3. Lis `LAKEHOUSE_PATH` depuis l'environnement et expose `path(layer, table)`.
# 4. Semaine 7 : prepare le chemin `abfss://...` pour Azure.
#
# VALIDATION (c'est fini quand...)
# `get_spark('test')` demarre et peut ecrire une petite table Delta.
#
# INDICES
# - Les versions de pyspark, delta-spark et du package Kafka doivent etre compatibles.
# ============================================================

import os


def lakehouse_path(layer: str, table: str) -> str:
    base = os.getenv("LAKEHOUSE_PATH", "./data/lakehouse")
    return f"{base}/{layer}/{table}"


def get_spark(app_name: str):
    # TODO : SparkSession.builder + config Delta (spark.sql.extensions, spark.sql.catalog.spark_catalog)
    raise NotImplementedError
