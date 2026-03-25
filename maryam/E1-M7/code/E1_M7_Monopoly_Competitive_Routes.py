from pyspark.sql import functions as F

# ============================================================
# E1-M7: Network Analysis — Monopoly vs Competitive Routes
# Student: Maryam
# ============================================================

df = spark.table("flight_db.itineraries")
raw = spark.read.option("header", "true").csv("hdfs://node-master:9000/user/mary/flight/itineraries/")

# Subtask 1: Count unique airlines per route
df_clean = df.filter(
    F.col("startingairport").isNotNull() &
    F.col("destinationairport").isNotNull() &
    (F.col("startingairport") != "startingAirport") &
    F.col("segmentsairlinename").isNotNull()
).withColumn(
    "airline",
    F.split(F.col("segmentsairlinename"), "\|\|").getItem(0)
)

route_airlines = df_clean.groupBy(
    "startingairport", "destinationairport"
).agg(
    F.countDistinct("airline").alias("airline_count"),
    F.round(F.avg(F.col("totalfare").cast("float")), 2).alias("avg_fare")
)

# Monopoly routes
monopoly = route_airlines.filter(F.col("airline_count") == 1).orderBy(F.desc("avg_fare"))
print("=== MONOPOLY ROUTES (1 airline) ===")
monopoly.show(10, truncate=False)

# Competitive routes
competitive = route_airlines.filter(F.col("airline_count") >= 3).orderBy(F.desc("avg_fare"))
print("=== COMPETITIVE ROUTES (3+ airlines) ===")
competitive.show(10, truncate=False)

# Price per mile per airline
airline_ppm = raw.filter(
    F.col("startingAirport").isNotNull() &
    (F.col("startingAirport") != "startingAirport") &
    F.col("totalTravelDistance").isNotNull() &
    (F.col("totalTravelDistance") != "NULL") &
    (F.col("totalTravelDistance") != "")
).withColumn(
    "airline",
    F.split(F.col("segmentsAirlineName"), "\|\|").getItem(0)
).withColumn(
    "distance", F.col("totalTravelDistance").cast("float")
).withColumn(
    "fare", F.col("totalFare").cast("float")
).filter(
    (F.col("distance") > 0) &
    F.col("distance").isNotNull() &
    F.col("fare").isNotNull()
).withColumn(
    "price_per_mile",
    F.round(F.col("fare") / F.col("distance"), 4)
).groupBy("airline").agg(
    F.count("*").alias("flight_count"),
    F.round(F.avg("fare"), 2).alias("avg_fare"),
    F.round(F.avg("price_per_mile"), 4).alias("avg_price_per_mile")
).orderBy(F.desc("avg_price_per_mile"))

airline_ppm.show(15, truncate=False)