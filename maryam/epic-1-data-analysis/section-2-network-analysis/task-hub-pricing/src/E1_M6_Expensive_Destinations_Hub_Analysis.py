from pyspark.sql import functions as F

# ============================================================
# E1-M6: Network Analysis — Pricing by airport, hub comparison
#        and monopoly routes
# Student: Maryam
# ============================================================

df = spark.table("flight_db.itineraries")
airports_raw = spark.read.option("header", "true").csv("hdfs://node-master:9000/user/mary/flight/airports/")
raw = spark.read.option("header", "true").csv("hdfs://node-master:9000/user/mary/flight/itineraries/")

# Subtask 1: Top 10 most expensive destination airports
top10_expensive_dest = df.filter(
    F.col("destinationairport").isNotNull() &
    (F.col("destinationairport") != "destinationAirport")
).groupBy("destinationairport").agg(
    F.round(F.avg(F.col("totalfare").cast("float")), 2).alias("avg_fare"),
    F.count("*").alias("flight_count")
).join(
    airports_raw.select("iata_code", "name", "municipality"),
    F.col("destinationairport") == F.col("iata_code")
).select(
    "destinationairport", "name", "municipality", "avg_fare", "flight_count"
).orderBy(F.desc("avg_fare")).limit(10)
top10_expensive_dest.show(truncate=False)

# Subtask 2: Top 20 routes with highest non-stop volume
top20_nonstop = df.filter(
    F.col("isnonstop").isNotNull() &
    (F.col("isnonstop") == "True") &
    (F.col("startingairport") != "startingAirport")
).groupBy("startingairport", "destinationairport").agg(
    F.count("*").alias("nonstop_count"),
    F.round(F.avg(F.col("totalfare").cast("float")), 2).alias("avg_fare")
).orderBy(F.desc("nonstop_count")).limit(20)
top20_nonstop.show(truncate=False)

# Subtask 3: Hub type analysis
hub_analysis = df.filter(
    F.col("startingairport").isNotNull() &
    (F.col("startingairport") != "startingAirport")
).join(
    airports_raw.select("iata_code", "type"),
    df["startingairport"] == airports_raw["iata_code"]
).groupBy("type").agg(
    F.round(F.avg(F.col("totalfare").cast("float")), 2).alias("avg_fare"),
    F.count("*").alias("flight_count")
).orderBy(F.desc("avg_fare"))
hub_analysis.show(truncate=False)

# Subtask 4: Most expensive outbound regions
expensive_by_region = df.filter(
    F.col("startingairport").isNotNull() &
    (F.col("startingairport") != "startingAirport")
).join(
    airports_raw.select("iata_code", "iso_region", "municipality"),
    df["startingairport"] == airports_raw["iata_code"]
).groupBy("iso_region", "municipality").agg(
    F.round(F.avg(F.col("totalfare").cast("float")), 2).alias("avg_outbound_fare"),
    F.count("*").alias("flight_count")
).orderBy(F.desc("avg_outbound_fare"))
expensive_by_region.show(20, truncate=False)

# Subtask 5: Monopoly vs competitive routes
route_airlines = raw.filter(
    F.col("startingAirport").isNotNull() &
    F.col("destinationAirport").isNotNull() &
    (F.col("startingAirport") != "startingAirport") &
    F.col("segmentsAirlineName").isNotNull()
).withColumn(
    "airline", F.split(F.col("segmentsAirlineName"), "\|\|").getItem(0)
).groupBy("startingAirport", "destinationAirport").agg(
    F.countDistinct("airline").alias("airline_count"),
    F.round(F.avg(F.col("totalFare").cast("float")), 2).alias("avg_fare")
)

print("=== MONOPOLY ROUTES ===")
route_airlines.filter(F.col("airline_count") == 1).orderBy(F.desc("avg_fare")).show(10, truncate=False)
print("=== COMPETITIVE ROUTES ===")
route_airlines.filter(F.col("airline_count") >= 3).orderBy(F.desc("avg_fare")).show(10, truncate=False)

# Subtask 6: Price per mile by airline
airline_ppm = raw.filter(
    F.col("startingAirport").isNotNull() &
    (F.col("startingAirport") != "startingAirport") &
    F.col("totalTravelDistance").isNotNull() &
    (F.col("totalTravelDistance") != "NULL") &
    (F.col("totalTravelDistance") != "")
).withColumn(
    "airline", F.split(F.col("segmentsAirlineName"), "\|\|").getItem(0)
).withColumn(
    "distance", F.col("totalTravelDistance").cast("float")
).withColumn(
    "fare", F.col("totalFare").cast("float")
).filter(
    (F.col("distance") > 0) &
    F.col("distance").isNotNull() &
    F.col("fare").isNotNull()
).withColumn(
    "price_per_mile", F.round(F.col("fare") / F.col("distance"), 4)
).groupBy("airline").agg(
    F.count("*").alias("flight_count"),
    F.round(F.avg("fare"), 2).alias("avg_fare"),
    F.round(F.avg("price_per_mile"), 4).alias("avg_price_per_mile")
).orderBy(F.desc("avg_price_per_mile"))
airline_ppm.show(15, truncate=False)

# Subtask 7: Legacy vs budget at top 5 hubs
legacy = ["American Airlines", "Delta", "United", "Alaska Airlines"]
budget = ["Spirit Airlines", "Frontier Airlines", "JetBlue Airways", "Sun Country Airlines"]

df_tagged = raw.filter(
    F.col("startingAirport").isNotNull() &
    (F.col("startingAirport") != "startingAirport")
).withColumn(
    "airline", F.split(F.col("segmentsAirlineName"), "\|\|").getItem(0)
).withColumn(
    "carrier_type",
    F.when(F.col("airline").isin(legacy), "Legacy")
    .when(F.col("airline").isin(budget), "Budget")
    .otherwise("Other")
).filter(F.col("carrier_type").isin("Legacy", "Budget"))

top5_hubs = raw.filter(
    F.col("startingAirport").isNotNull() &
    (F.col("startingAirport") != "startingAirport")
).groupBy("startingAirport").count()\
.orderBy(F.desc("count")).limit(5).select("startingAirport")

hub_list = [row["startingAirport"] for row in top5_hubs.collect()]

hub_comparison = df_tagged.filter(
    F.col("startingAirport").isin(hub_list)
).groupBy("startingAirport", "carrier_type").agg(
    F.round(F.avg(F.col("totalFare").cast("float")), 2).alias("avg_fare"),
    F.count("*").alias("flight_count")
).orderBy("startingAirport", "carrier_type")
hub_comparison.show(20, truncate=False)