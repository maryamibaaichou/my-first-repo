# E1-H3: Aircraft Body Type Pricing by Distance

from pyspark.sql.functions import col, when, avg, count, upper

body_analysis = flights_df.filter(col("totalTravelDistance").isNotNull()) \
    .withColumn("body_type",
        when(upper(col("segmentsEquipmentDescription")).rlike("777|787|747|A380|A350|A330"), "Wide-body")
       .when(upper(col("segmentsEquipmentDescription")).rlike("ERJ|CRJ|E175|E145|E170|ATR"), "Regional jet")
       .otherwise("Narrow-body")
    ) \
    .withColumn("distance_bucket",
        when(col("totalTravelDistance").cast("double") < 500,  "A_short <500mi")
       .when(col("totalTravelDistance").cast("double") < 1000, "B_medium 500-1k mi")
       .when(col("totalTravelDistance").cast("double") < 2000, "C_long 1-2k mi")
       .otherwise("D_ultra >2k mi")
    ) \
    .groupBy("body_type", "distance_bucket") \
    .agg(avg(col("totalFare").cast("double")).alias("avg_fare"), count("*").alias("n")) \
    .orderBy("distance_bucket", "avg_fare")

z.show(body_analysis)
