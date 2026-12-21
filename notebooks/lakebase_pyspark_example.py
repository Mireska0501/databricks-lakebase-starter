"""Example PySpark job for Databricks: read, aggregate, show.

This is an EXAMPLE that runs on a Databricks cluster (or any Spark
session). It reads a small CSV of app events, aggregates by event
type, and shows the result. It contains no workspace host, token,
or any other credential, and no reference to a specific workspace.

To use it on Databricks:
  1. Upload a CSV with columns ``event_name,user_id,value`` to a
     volume or DBFS path, and set ``INPUT_PATH`` below to that path.
  2. Attach this file to a cluster (or a job) and run it.

To run the aggregation logic without Spark, see
``src/lakebase_demo/demo.py`` — the same sample data runs locally
with ``python -m lakebase_demo --local``.
"""

INPUT_PATH = "/Volumes/<catalog>/<schema>/<volume>/app_events.csv"


def aggregate_events(spark, input_path: str = INPUT_PATH):
    """Read events and return per-event aggregates as a DataFrame."""
    from pyspark.sql import functions as F

    df = spark.read.csv(input_path, header=True, inferSchema=True)
    return (
        df.groupBy("event_name")
        .agg(
            F.count("value").alias("n_events"),
            F.sum("value").alias("total_value"),
            F.avg("value").alias("avg_value"),
        )
        .orderBy("event_name")
    )


def main() -> None:
    from pyspark.sql import SparkSession

    spark = SparkSession.builder.appName("lakebase-starter-example").getOrCreate()
    result = aggregate_events(spark)
    result.show()


if __name__ == "__main__":
    main()
