# ============================================================
# DAG Airflow : ingestion des cours
# ============================================================
#
# OBJECTIF
# Collecter les cours a intervalle regulier en respectant les limites de l'API.
#
# CE QUE TU DOIS FAIRE
# 1. Planifie selon la frequence de ton API (ex. toutes les 5 min en heures de marche).
# 2. Tache : lancer `prices_collector.py`.
# 3. Ajoute une tache de controle : le nombre de lignes collectees > 0.
#
# VALIDATION (c'est fini quand...)
# Les cours arrivent dans Kafka a chaque execution.
# ============================================================

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="market_ingestion",
    start_date=datetime(2026, 11, 1),
    schedule="*/5 * * * *",
    catchup=False,
    default_args={"retries": 3, "retry_delay": timedelta(minutes=1)},
) as dag:
    fetch = BashOperator(task_id="fetch_prices", bash_command="echo TODO lancer le collecteur")
