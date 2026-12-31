# FinPulse Radar roadmap

The [project README](../README.md) describes the runnable system. The areas below capture remaining work from the original eight-week plan.

| Area | Next milestone |
| --- | --- |
| Source coverage | Validate a small universe of listed companies against permitted news sources and publish repeatable ingestion quality checks. |
| Kafka and replay | Exercise producer, consumer, and dead-letter queue behavior against a real broker and measure ingestion latency. |
| Spark and Delta | Validate Bronze, Silver, and Gold together. Add repeatable replay tests, idempotent table writes, and a policy for late-arriving records. |
| Market analysis | Evaluate financial sentiment models against the current rules. Validate return windows and volume signals across source coverage and trading sessions. |
| Serving and search | Exercise PostgreSQL end to end, evaluate OpenSearch against current text search, and measure API performance. |
| Operations | Validate Airflow schedules, set up operational monitoring, and test deployment with Azure storage and secret management. |
| Demo | Publish a reproducible walkthrough and report measured pipeline latency and data-quality results. |
