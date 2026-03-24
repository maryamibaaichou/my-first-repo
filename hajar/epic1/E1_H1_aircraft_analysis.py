# E1-H1: Aircraft Model Usage and Pricing
# Story: Aviation & Equipment - Aircraft model usage and pricing

from pyspark.sql.functions import split, trim, element_at, avg, count, desc, when, upper, col

# Load data
flights_df = spark.read.csv("hdfs://localhost:9000/data/aviation/flights/itineraries_sample.csv", header=True, inferSchema=True)

# 1. Top 10 aircraft models by flight count
aircraft = flights_df.withColumn(
    "model", trim(element_at(split(col("segmentsEquipmentDescription"), r"\|\|"), 1))
).groupBy("model") \
 .agg(count("*").alias("flight_count"), avg(col("totalFare").cast("double")).alias("avg_fare")) \
 .orderBy(desc("flight_count")) \
 .limit(10)

z.show(aircraft)

# 2. Boeing vs Airbus comparison
boeing_airbus = flights_df.withColumn(
    "maker",
    when(upper(col("segmentsEquipmentDescription")).contains("BOEING"), "Boeing")
   .when(upper(col("segmentsEquipmentDescription")).contains("AIRBUS"), "Airbus")
   .otherwise(None)
).filter("maker IS NOT NULL") \
 .groupBy("maker") \
 .agg(count("*").alias("flights"), avg(col("totalFare").cast("double")).alias("avg_fare"))

z.show(boeing_airbus)

# 3. Zero seats vs available seats price comparison
seat_analysis = flights_df.withColumn(
    "seat_status",
    when(col("seatsRemaining").cast("int") == 0, "Zero seats")
    .otherwise("Has seats")
).groupBy("seat_status") \
 .agg(count("*").alias("n"), avg(col("totalFare").cast("double")).alias("avg_fare"))

z.show(seat_analysis)
