from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


def _notify_failure(context):
    dag_id = context.get("dag").dag_id if context.get("dag") else "unknown"
    task_id = context.get("task_instance").task_id if context.get("task_instance") else "unknown"
    print(f"ALERT: DAG {dag_id} task {task_id} failed")


with DAG(
    dag_id="lakehouse_maintenance",
    start_date=datetime(2026, 11, 1),
    schedule="0 2 * * *",
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=10), "on_failure_callback": _notify_failure},
    tags=["finpulse", "maintenance"],
) as dag:
    optimize = BashOperator(
        task_id="optimize_tables",
        bash_command=(
            "cd /opt/airflow/finpulse-radar && "
            "python -c \"print('OPTIMIZE: local JSONL lakehouse uses deterministic rewrites; Delta OPTIMIZE pending')\""
        ),
    )

    quality_checks = BashOperator(
        task_id="quality_checks",
        bash_command=(
            "cd /opt/airflow/finpulse-radar && "
            "python -m pytest tests/data_quality/test_silver_quality.py -q"
        ),
    )

    freshness_report = BashOperator(
        task_id="freshness_report",
        bash_command=(
            "cd /opt/airflow/finpulse-radar && "
            "python -c \"from apps.api.repository import read_table; "
            "print({k: len(read_table(*v)) for k,v in [('news',('silver','news.jsonl')),('market',('silver','market_prices.jsonl')),('gold',('gold','news_market_correlation.jsonl'))]})\""
        ),
    )

    optimize >> quality_checks >> freshness_report

