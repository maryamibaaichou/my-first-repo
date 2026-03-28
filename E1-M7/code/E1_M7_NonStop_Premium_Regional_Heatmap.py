from pyspark.sql import functions as F

# ============================================================
# E1-M7: Network Analysis — Non-stop premium and regional
#        price heatmap
# Student: Maryam
# ============================================================

raw = spark.read.option("header", "true").csv("hdfs://node-master:9000/user/mary/flight/itineraries/")
airports_raw = spark.read.option("header", "true").csv("hdfs://node-master:9000/user/mary/flight/airports/")

# Subtask 1: Top 20 busiest routes
top20_routes = raw.filter(
    F.col("startingAirport").isNotNull() &
    F.col("destinationAirport").isNotNull() &
    (F.col("startingAirport") != "startingAirport")
).groupBy("startingAirport", "destinationAirport").agg(
    F.count("*").alias("total_flights"),
    F.round(F.avg(F.col("totalFare").cast("float")), 2).alias("avg_fare")
).orderBy(F.desc("total_flights")).limit(20)
top20_routes.show(truncate=False)

# Subtask 2 & 3: Non-stop vs multi-leg + layover premium
route_nonstop = raw.filter(
    F.col("startingAirport").isNotNull() &
    F.col("destinationAirport").isNotNull() &
    (F.col("startingAirport") != "startingAirport") &
    F.col("isNonStop").isin("True", "False")
).groupBy("startingAirport", "destinationAirport", "isNonStop").agg(
    F.count("*").alias("flight_count"),
    F.round(F.avg(F.col("totalFare").cast("float")), 2).alias("avg_fare")
)

pivot = route_nonstop.groupBy("startingAirport", "destinationAirport").pivot(
    "isNonStop", ["True", "False"]
).agg(F.first("avg_fare")).withColumnRenamed("True", "nonstop_avg").withColumnRenamed("False", "multileg_avg")

layover_premium = pivot.filter(
    F.col("nonstop_avg").isNotNull() &
    F.col("multileg_avg").isNotNull()
).withColumn(
    "layover_premium",
    F.round(F.col("nonstop_avg") - F.col("multileg_avg"), 2)
).orderBy(F.desc("layover_premium"))
layover_premium.show(20, truncate=False)

# Subtask 4 & 5: Regional price heatmap
regional_pricing = raw.filter(
    F.col("startingAirport").isNotNull() &
    (F.col("startingAirport") != "startingAirport")
).join(
    airports_raw.select("iata_code", "iso_region", "municipality"),
    raw["startingAirport"] == airports_raw["iata_code"]
).groupBy("iso_region", "municipality").agg(
    F.round(F.avg(F.col("totalFare").cast("float")), 2).alias("avg_outbound_fare"),
    F.count("*").alias("flight_count")
).orderBy(F.desc("avg_outbound_fare"))
regional_pricing.show(20, truncate=False)
z.show(regional_pricing)

# Summary
summary = """
╔══════════════════════════════════════════════════════════════╗
║      E1-M7 NON-STOP PREMIUM & REGIONAL HEATMAP SUMMARY       ║
╠══════════════════════════════════════════════════════════════╣
║  TOP 3 BUSIEST ROUTES                                        ║
║  LGA -> LAX : 133,708 flights  avg $444.60                  ║
║  LAX -> LGA : 130,667 flights  avg $479.20                  ║
║  LAX -> BOS : 128,052 flights  avg $513.75                  ║
╠══════════════════════════════════════════════════════════════╣
║  NON-STOP vs MULTI-LEG LAYOVER PREMIUM                       ║
║  IAD -> PHL : Non-Stop $723.60  Multi-Leg $391.05  +$332.55 ║
║  OAK -> DFW : Non-Stop $723.60  Multi-Leg $448.78  +$274.82 ║
║  OAK -> ATL : Non-Stop $723.60  Multi-Leg $590.51  +$133.09 ║
║  LAX -> BOS : Non-Stop $545.98  Multi-Leg $502.43  +$43.55  ║
╠══════════════════════════════════════════════════════════════╣
║  REGIONAL PRICE HEATMAP                                      ║
║  Most expensive : Oakland US-CA       $568.70               ║
║  2nd expensive  : San Francisco US-CA $533.97               ║
║  Cheapest       : Boston US-MA        $301.08               ║
║  California airports dominate top 3 most expensive regions  ║
╚══════════════════════════════════════════════════════════════╝
"""
print(summary)