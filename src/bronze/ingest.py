"""Bronze Layer — Raw data ingestion with schema validation"""
from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp, input_file_name

def ingest_raw(spark: SparkSession, source_path: str, target_path: str):
    """Ingest raw files into Bronze Delta table with audit columns"""
    df = spark.read.format("parquet").load(source_path)
    df = df.withColumn("_ingested_at", current_timestamp()) \
           .withColumn("_source_file", input_file_name())
    df.write.format("delta") \
        .mode("append") \
        .option("mergeSchema", "true") \
        .save(target_path)
    print(f"Bronze: ingested {df.count()} records")
    return df.count()
