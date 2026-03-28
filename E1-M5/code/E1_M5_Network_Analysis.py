from pyspark.sql import functions as F

# ============================================================
# E1-M5: Network Analysis — Airport counts, quality checks
#        and route frequency
# Student: Maryam
# ============================================================

df = spark.table("flight_db.itineraries")
airports_raw = spark.read.option("header", "true").csv("hdfs://node-master:9000/user/mary/flight/airports/")

# Subtask 1: Count unique origin and destination airports
unique_origins = df.filter(
    F.col("startingairport") != "startingAirport"
).select("startingairport").distinct().count()

unique_destinations = df.filter(
    F.col("destinationairport") != "destinationAirport"
).select("destinationairport").distinct().count()

print(f"Unique origin airports:      {unique_origins}")
print(f"Unique destination airports: {unique_destinations}")

# Subtask 2 & 3: Data quality report - null totalTravelDistance
total = df.filter(F.col("flightdate") != "flightDate").count()
null_distance = df.filter(
    (F.col("flightdate") != "flightDate") &
    F.col("totaltraveldistance").isNull()
).count()
pct = round(null_distance / total * 100, 2)
print(f"\n=== DATA QUALITY REPORT ===")
print(f"Total records:        {total:,}")
print(f"Null/missing records: {null_distance:,}")
print(f"Percentage affected:  {pct}%")
print(f"Valid records:        {total - null_distance:,}")

# Subtask 4: Top 10 longest flights
top10_longest = df.filter(
    (F.col("flightdate") != "flightDate") &
    F.col("totaltraveldistance").isNotNull()
).withColumn(
    "distance", F.col("totaltraveldistance").cast("integer")
).filter(F.col("distance") > 0)\
.select(
    "startingairport",
    "destinationairport",
    "distance",
    F.round(F.col("totalfare").cast("float"), 2).alias("totalfare"),
    F.split(F.col("segmentsairlinename"), "\|\|").getItem(0).alias("airline")
).orderBy(F.desc("distance")).limit(10)
top10_longest.show(truncate=False)

# Subtask 5: Top 20 most frequent routes
top20_routes = df.filter(
    F.col("startingairport").isNotNull() &
    F.col("destinationairport").isNotNull() &
    (F.col("startingairport") != "startingAirport")
).groupBy("startingairport", "destinationairport").agg(
    F.count("*").alias("flight_count"),
    F.round(F.avg(F.col("totalfare").cast("float")), 2).alias("avg_fare")
).orderBy(F.desc("flight_count")).limit(20)
top20_routes.show(truncate=False)

# Subtask 6: Top 10 municipalities with most outbound flights
outbound = df.filter(
    F.col("startingairport").isNotNull() &
    (F.col("startingairport") != "startingAirport")
).groupBy("startingairport").agg(
    F.count("*").alias("outbound_flights")
)
top10_municipalities = outbound.join(
    airports_raw.select("iata_code", "municipality"),
    outbound["startingairport"] == airports_raw["iata_code"]
).groupBy("municipality").agg(
    F.sum("outbound_flights").alias("total_outbound")
).orderBy(F.desc("total_outbound")).limit(10)
top10_municipalities.show(truncate=False)

# Subtask 7: Top 5 regions with most active airports
top5_regions = airports_raw.filter(
    F.col("iso_region").isNotNull() &
    (F.col("iso_region") != "iso_region")
).groupBy("iso_region").agg(
    F.count("*").alias("airport_count")
).orderBy(F.desc("airport_count")).limit(5)
top5_regions.show(truncate=False)

# Summary cards
print("""
╔══════════════════════════════════════════════════════════════╗
║         E1-M5 NETWORK ANALYSIS SUMMARY                       ║
╠══════════════════════════════════════════════════════════════╣
║  AIRPORT COVERAGE                                            ║
║  Unique Origin Airports      : 16                            ║
║  Unique Destination Airports : 16                            ║
╠══════════════════════════════════════════════════════════════╣
║  DATA QUALITY REPORT                                         ║
║  Total Records               : 15,000,000                    ║
║  Missing Distance Records    : 1,154,954  (7.70%)            ║
║  Valid Distance Records      : 13,845,047 (92.30%)           ║
╠══════════════════════════════════════════════════════════════╣
║  TOP 3 LONGEST FLIGHTS                                       ║
║  SFO → JFK  : 4,430 miles  $1,240.11  (United)              ║
║  MIA → SFO  : 3,958 miles  $678.20    (JetBlue)             ║
║  SFO → MIA  : 3,958 miles  $931.60    (Alaska)              ║
╠══════════════════════════════════════════════════════════════╣
║  TOP 3 BUSIEST ROUTES                                        ║
║  LGA → LAX  : 133,708 flights  avg $444.60                  ║
║  LAX → LGA  : 130,667 flights  avg $479.20                  ║
║  LAX → BOS  : 128,052 flights  avg $513.75                  ║
╠══════════════════════════════════════════════════════════════╣
║  TOP 3 BUSIEST MUNICIPALITIES                                ║
║  New York      : 1,892,967 outbound flights                  ║
║  Los Angeles   : 1,500,447 outbound flights                  ║
║  Boston        : 1,098,702 outbound flights                  ║
╠══════════════════════════════════════════════════════════════╣
║  TOP 3 MOST ACTIVE REGIONS                                   ║
║  US-TX (Texas)      : 3,699 airports                        ║
║  US-CA (California) : 2,338 airports                        ║
║  BR-SP (Brazil/SP)  : 1,236 airports                        ║
╚══════════════════════════════════════════════════════════════╝
""")