import os
from pathlib import Path


def lakehouse_path(layer: str, table: str) -> str:
    base = os.getenv("LAKEHOUSE_PATH", "./data/lakehouse")
    return str(Path(base) / layer / table)


def kafka_bootstrap_servers() -> str:
    return os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")


def spark_packages() -> str:
    return os.getenv("SPARK_PACKAGES", "io.delta:delta-spark_2.12:3.2.0,org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1")


def get_spark(app_name: str):
    """Create a Spark session configured for Delta Lake when dependencies are installed."""
    try:
        from delta import configure_spark_with_delta_pip
        from pyspark.sql import SparkSession
    except Exception as exc:  # pragma: no cover - depends on optional runtime
        raise RuntimeError(
            "Spark/Delta dependencies are not installed. Install pyspark and delta-spark to use Spark jobs."
        ) from exc

    builder = (
        SparkSession.builder.appName(app_name)
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.sql.shuffle.partitions", os.getenv("SPARK_SHUFFLE_PARTITIONS", "4"))
    )
    packages = spark_packages()
    if packages:
        builder = builder.config("spark.jars.packages", packages)
    return configure_spark_with_delta_pip(builder).getOrCreate()

