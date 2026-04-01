"""Silver Layer — Cleaned, validated, deduplicated data"""
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, trim
from delta.tables import DeltaTable

def transform_to_silver(spark: SparkSession, bronze_path: str, silver_path: str):
    """Clean and validate Bronze data, write to Silver with Z-ordering"""
    df = spark.read.format("delta").load(bronze_path)
    df_clean = df.dropDuplicates() \
                 .filter(col("id").isNotNull()) \
                 .withColumn("name", trim(col("name")))
    df_clean.write.format("delta") \
        .mode("overwrite") \
        .option("overwriteSchema", "true") \
        .save(silver_path)
    spark.sql(f"OPTIMIZE delta.`{silver_path}` ZORDER BY (id, date)")
    print(f"Silver: {df_clean.count()} clean records written")
