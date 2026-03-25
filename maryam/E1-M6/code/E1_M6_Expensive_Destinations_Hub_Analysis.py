from pyspark.sql import functions as F

# ============================================================
# E1-M6: Network Analysis — Expensive destinations, non-stop
#        routes, hub vs regional pricing
# Student: Maryam
# ============================================================

df = spark.table("flight_db.itineraries")
airports_raw = spark.read.option("header", "true").csv("hdfs://node-master:9000/user/mary/flight/airports/")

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

# Subtask 3: Small regional vs large international hub pricing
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

# Subtask 4: Most expensive outbound flights by region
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

# Summary cards
print("""
╔══════════════════════════════════════════════════════════════╗
║         E1-M6 NETWORK ANALYSIS SUMMARY                       ║
╠══════════════════════════════════════════════════════════════╣
║  TOP 3 MOST EXPENSIVE DESTINATIONS                           ║
║  OAK (Oakland)        : $589.45 avg fare                    ║
║  SFO (San Francisco)  : $507.73 avg fare                    ║
║  LAX (Los Angeles)    : $419.10 avg fare                    ║
╠══════════════════════════════════════════════════════════════╣
║  TOP 3 BUSIEST NON-STOP ROUTES                               ║
║  ORD → LGA : 77,229 non-stop flights  avg $193.32           ║
║  LGA → ORD : 76,461 non-stop flights  avg $190.57           ║
║  JFK → LAX : 67,981 non-stop flights  avg $446.37           ║
╠══════════════════════════════════════════════════════════════╣
║  HUB TYPE ANALYSIS                                           ║
║  Dataset contains large airports only                        ║
║  All 16 airports classified as large_airport                 ║
║  Avg fare across all hubs: $377.08                          ║
╠══════════════════════════════════════════════════════════════╣
║  MOST EXPENSIVE OUTBOUND REGIONS                             ║
║  US-CA Oakland        : $568.70 avg outbound fare           ║
║  US-CA San Francisco  : $533.97 avg outbound fare           ║
║  US-CA Los Angeles    : $449.11 avg outbound fare           ║
║  CHEAPEST: US-MA Boston : $301.08 avg outbound fare         ║
║  California is consistently the most expensive region        ║
╚══════════════════════════════════════════════════════════════╝
""")
