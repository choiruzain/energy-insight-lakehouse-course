# Start one local Spark worker with Delta support
from tempfile import mkdtemp
from delta import configure_spark_with_delta_pip
from pyspark.sql import SparkSession

builder = (
    SparkSession.builder.master("local[1]")
    .config("spark.driver.memory", "512m")
    .config("spark.sql.shuffle.partitions", "1")
    .config("spark.databricks.delta.snapshotPartitions", "1")
    .config("spark.sql.extensions",
            "io.delta.sql.DeltaSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog")
)
spark = configure_spark_with_delta_pip(builder).getOrCreate()

# Make a fresh table each time, then append one row
path = mkdtemp() + "/demo"
spark.range(2).write.format("delta").save(path)
spark.range(2, 3).write.format("delta").mode("append").save(path)

# Compare the first version with the current one
table = f"delta.`{path}`"
spark.sql(f"DESCRIBE HISTORY {table}").select("version").show()
spark.sql(f"SELECT count(*) FROM {table} VERSION AS OF 0").show()
spark.sql(f"SELECT count(*) FROM {table}").show()
spark.stop()
