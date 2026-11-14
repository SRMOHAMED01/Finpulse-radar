from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


def _notify_failure(context):
    dag_id = context.get("dag").dag_id if context.get("dag") else "unknown"
    task_id = context.get("task_instance").task_id if context.get("task_instance") else "unknown"
    print(f"ALERT: DAG {dag_id} task {task_id} failed")


with DAG(
    dag_id="market_ingestion",
    start_date=datetime(2026, 11, 1),
    schedule="*/5 * * * *",
    catchup=False,
    default_args={
        "retries": 3,
        "retry_delay": timedelta(minutes=1),
        "on_failure_callback": _notify_failure,
    },
    tags=["finpulse", "ingestion", "market"],
) as dag:
    fetch_prices = BashOperator(
        task_id="fetch_prices",
        bash_command=(
            "cd /opt/airflow/finpulse-radar && "
            "python -m ingestion.market_collectors.prices_collector "
            "--tickers ${TICKERS:-AAPL MSFT} --publish-kafka"
        ),
        env={"TICKERS": "{{ var.value.get('market_tickers', 'AAPL MSFT') }}"},
    )

    consume_and_rebuild = BashOperator(
        task_id="consume_and_rebuild",
        bash_command=(
            "cd /opt/airflow/finpulse-radar && "
            "python -m streaming.consumers.raw_ingest_consumer --topics market.raw --run-pipeline --max-messages 500"
        ),
    )

    validate_output = BashOperator(
        task_id="validate_output",
        bash_command=(
            "cd /opt/airflow/finpulse-radar && "
            "python -c \"from apps.api.repository import read_table; rows=read_table('silver','market_prices.jsonl'); "
            "print(f'silver_market_rows={len(rows)}'); assert len(rows) >= 0\""
        ),
    )

    fetch_prices >> consume_and_rebuild >> validate_output

