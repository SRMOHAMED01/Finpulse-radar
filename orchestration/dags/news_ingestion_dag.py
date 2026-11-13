from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


def _notify_failure(context):
    dag_id = context.get("dag").dag_id if context.get("dag") else "unknown"
    task_id = context.get("task_instance").task_id if context.get("task_instance") else "unknown"
    print(f"ALERT: DAG {dag_id} task {task_id} failed")


with DAG(
    dag_id="news_ingestion",
    start_date=datetime(2026, 11, 1),
    schedule="*/30 * * * *",
    catchup=False,
    default_args={
        "retries": 3,
        "retry_delay": timedelta(minutes=2),
        "on_failure_callback": _notify_failure,
    },
    tags=["finpulse", "ingestion", "news"],
) as dag:
    crawl = BashOperator(
        task_id="crawl_news",
        bash_command=(
            "cd /opt/airflow/finpulse-radar && "
            "python -m ingestion.news_crawler.finpulse_news --start-url ${START_URL:-https://example.invalid}"
        ),
        env={"START_URL": "{{ var.value.get('news_start_url', 'https://example.invalid') }}"},
    )

    rebuild = BashOperator(
        task_id="rebuild_local_pipeline",
        bash_command="cd /opt/airflow/finpulse-radar && python -m processing.local_pipeline",
    )

    crawl >> rebuild

