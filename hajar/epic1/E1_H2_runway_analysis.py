# E1-H2: Runway Length Impact on Ticket Price

from pyspark.sql.functions import col, when, avg, count, max as spark_max

runways_df = spark.read.csv("hdfs://localhost:9000/data/aviation/runways/runways.csv", header=True, inferSchema=True)
airports_df = spark.read.csv("hdfs://localhost:9000/data/aviation/airports/airports.csv", header=True, inferSchema=True)

best_runway = runways_df.filter(col("closed") == 0) \
    .groupBy("airport_ident") \
    .agg(spark_max(col("length_ft").cast("double")).alias("max_runway_ft"))

result = flights_df \
    .join(airports_df, flights_df.destinationAirport == airports_df.iata_code, "left") \
    .join(best_runway, airports_df.ident == best_runway.airport_ident, "left") \
    .withColumn("runway_tier",
        when(col("max_runway_ft") < 5000,  "1_short  <5k ft")
       .when(col("max_runway_ft") < 8000,  "2_medium 5-8k ft")
       .when(col("max_runway_ft") < 10000, "3_long   8-10k ft")
       .otherwise("4_major  >10k ft")
    ) \
    .groupBy("runway_tier") \
    .agg(avg(col("totalFare").cast("double")).alias("avg_fare"), count("*").alias("n_flights")) \
    .orderBy("runway_tier")

z.show(result)
