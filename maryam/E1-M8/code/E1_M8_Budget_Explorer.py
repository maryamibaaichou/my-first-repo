# ============================================================
# E1-M8 | Visual Scenarios - Where Can I Afford to Go?
# Budget Explorer
# Project: Flight Ticket Meta Search and Analysis
# ============================================================


# ------------------------------------------------------------
# PARAGRAPH 1 - Data Load & Cache (run once)
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

raw = spark.read \
    .option("header", "true") \
    .option("inferSchema", "true") \
    .csv("hdfs://node-master:9000/user/mary/flight/itineraries/")

flights = raw.filter(
    (F.col("startingAirport") != "startingAirport") &
    F.col("totalFare").isNotNull() &
    F.col("totalTravelDistance").isNotNull() &
    F.col("startingAirport").isNotNull() &
    F.col("destinationAirport").isNotNull()
).select(
    F.col("startingAirport").alias("origin"),
    F.col("destinationAirport").alias("destination"),
    F.col("segmentsAirlineName").alias("airline"),
    F.col("totalFare").cast("double").alias("totalFare"),
    F.col("totalTravelDistance").cast("double").alias("distance")
).filter(
    (F.col("totalFare") > 0) &
    (F.col("distance") > 0)
)

best = flights.groupBy("origin", "destination", "airline").agg(
    F.min("totalFare").alias("totalFare"),
    F.round(F.avg("distance"), 1).alias("distance")
)

best.cache()
best.createOrReplaceTempView("best_flights")

print("Data loaded and cached")
print("Total routes:", best.count())
print("Sample rows:")
best.show(5, truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 2 - Budget Filter & Best-Value Logic
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

ORIGIN = z.select("Origin Airport", [
    ("ATL", "ATL"), ("BOS", "BOS"), ("CLT", "CLT"), ("DEN", "DEN"),
    ("DFW", "DFW"), ("DTW", "DTW"), ("EWR", "EWR"), ("IAD", "IAD"),
    ("JFK", "JFK"), ("LAX", "LAX"), ("LGA", "LGA"), ("MIA", "MIA"),
    ("OAK", "OAK"), ("ORD", "ORD"), ("PHL", "PHL"), ("SFO", "SFO")
], "JFK")

MAX_BUDGET = float(z.input("Max Budget ($)", "300"))

filtered = spark.sql(f"""
    SELECT
        origin,
        destination,
        SPLIT(airline, '\\\\|\\\\|')[0]  AS airline,
        ROUND(totalFare, 2)              AS totalFare,
        ROUND(distance, 1)               AS distance
    FROM best_flights
    WHERE origin    = '{ORIGIN}'
      AND totalFare <= {MAX_BUDGET}
""")

count = filtered.count()

if count == 0:
    print(f"No routes found from {ORIGIN} under ${MAX_BUDGET}.")
    print("Increase budget or select a different origin airport.")
else:
    w = Window.orderBy(F.desc("value_ratio"))
    result = filtered.withColumn(
        "value_ratio", F.round(F.col("distance") / F.col("totalFare"), 4)
    ).withColumn("rank", F.dense_rank().over(w))

    result.cache()
    result.createOrReplaceTempView("budget_results")

    best = result.filter(F.col("rank") == 1).first()

    print(f"Routes found from {ORIGIN} under ${MAX_BUDGET}: {count}")
    print(f"\nBest Value Destination : {best['destination']}")
    print(f"Airline                : {best['airline']}")
    print(f"Fare                   : ${best['totalFare']}")
    print(f"Distance               : {best['distance']} mi")
    print(f"Value Ratio            : {best['value_ratio']} mi/$")


# ------------------------------------------------------------
# PARAGRAPH 3 - Scatter Plot (distance vs totalFare)
# Interpreter: %spark.sql
# ------------------------------------------------------------

# SELECT
#     destination,
#     airline,
#     ROUND(totalFare, 2)            AS totalFare,
#     ROUND(distance, 1)             AS distance,
#     ROUND(distance / totalFare, 4) AS value_ratio
# FROM budget_results
# ORDER BY distance ASC
#
# Zeppelin Chart Settings:
#   XAxis  -> distance
#   YAxis  -> totalFare (AVG)
#   Group  -> destination


# ------------------------------------------------------------
# PARAGRAPH 4 - Best Value Destination
# Interpreter: %spark.sql
# ------------------------------------------------------------

# SELECT
#     destination,
#     airline,
#     ROUND(totalFare, 2)            AS totalFare,
#     ROUND(distance, 1)             AS distance,
#     ROUND(distance / totalFare, 4) AS value_ratio
# FROM budget_results
# WHERE rank = 1


# ------------------------------------------------------------
# PARAGRAPH 5 - Result Table
# Interpreter: %spark.sql
# ------------------------------------------------------------

# SELECT
#     destination,
#     airline,
#     ROUND(totalFare, 2)  AS fare,
#     ROUND(distance, 1)   AS distance_miles
# FROM budget_results
# ORDER BY totalFare ASC