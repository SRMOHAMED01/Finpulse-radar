# ============================================================
# DAG Airflow : ingestion des actualites
# ============================================================
#
# OBJECTIF
# Lancer le crawl automatiquement et reessayer en cas d'echec.
#
# CE QUE TU DOIS FAIRE
# 1. Cree un DAG qui tourne toutes les 30 min.
# 2. Tache 1 : lance le spider Scrapy (BashOperator ou DockerOperator).
# 3. Configure `retries=3` et `retry_delay`.
# 4. Ajoute un callback d'alerte en cas d'echec final.
# 5. Verifie `catchup=False`.
#
# VALIDATION (c'est fini quand...)
# Le DAG apparait dans Airflow et une execution manuelle reussit.
# ============================================================

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="news_ingestion",
    start_date=datetime(2026, 11, 1),
    schedule="*/30 * * * *",
    catchup=False,
    default_args={"retries": 3, "retry_delay": timedelta(minutes=2)},
) as dag:
    crawl = BashOperator(task_id="crawl_news", bash_command="echo TODO lancer scrapy")
