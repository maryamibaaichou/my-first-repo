# ============================================================
# E2-M3-M4 | Epic 2 - Section V: Ghost Fare Monitoring
# Sawtooth Anomaly Detection Engine & Price Manipulation Dashboard
# Project: Flight Ticket Meta Search and Analysis
# ============================================================


# ------------------------------------------------------------
# PARAGRAPH 1 - Title (Markdown)
# Interpreter: %md
# ------------------------------------------------------------

# E2-M3-M4 | Epic 2 Section V: Ghost Fare Monitoring
# Sawtooth Anomaly Detection Engine & Price Manipulation Dashboard
#
# Business Hypothesis: Certain airlines may use algorithms to manufacture
# a false inventory crisis. By displaying extremely low but unbookable
# Ghost Fares or inducing frequent price jumps in a short period, they
# pressure consumers into panic-buying at high prices.
#
# Data Sources:
# - Internal: flight_db.itineraries (Expedia dataset via Hive)
# - External: flight_db.airline_complaints (Trustpilot complaint data)
#
# Stories: E2-M3 (Subtasks 1-5) | E2-M4 (Subtasks 6-10)


# ------------------------------------------------------------
# PARAGRAPH 2 - E2-M3 Subtask 4: Load external complaint data
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

raw_complaints = spark.read \
    .option("header", "true") \
    .option("inferSchema", "true") \
    .csv("hdfs://node-master:9000/user/mary/complaints/airline_complaints.csv")

raw_complaints.write \
    .mode("overwrite") \
    .saveAsTable("flight_db.airline_complaints")

print("Hive table created: flight_db.airline_complaints")
raw_complaints.show(truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 3 - E2-M3 Subtasks 1, 2, 3: Sawtooth anomaly detection
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

raw = spark.table("flight_db.itineraries")

flights = raw.filter(
    F.col("startingAirport").isNotNull() &
    F.col("destinationAirport").isNotNull() &
    F.col("flightDate").isNotNull() &
    F.col("searchDate").isNotNull() &
    F.col("totalFare").isNotNull() &
    F.col("segmentsAirlineName").isNotNull() &
    (F.col("totalFare") > 0)
).select(
    F.col("startingAirport"),
    F.col("destinationAirport"),
    F.col("flightDate"),
    F.col("searchDate"),
    F.col("totalFare").cast("double"),
    F.col("segmentsAirlineName").alias("airline")
).withColumn(
    "airline", F.split(F.col("airline"), "\\|\\|")[0]
)

w = Window.partitionBy(
    "startingAirport", "destinationAirport", "flightDate", "airline"
).orderBy("searchDate")

price_changes = flights.withColumn(
    "prev_fare", F.lag("totalFare", 1).over(w)
).withColumn(
    "next_fare", F.lead("totalFare", 1).over(w)
).filter(
    F.col("prev_fare").isNotNull() &
    F.col("next_fare").isNotNull()
).withColumn(
    "price_jump_ratio",
    F.round(F.col("totalFare") / F.col("prev_fare"), 4)
).withColumn(
    "price_drop_ratio",
    F.round(F.col("next_fare") / F.col("totalFare"), 4)
).withColumn(
    "is_sawtooth",
    F.when(
        (F.col("price_jump_ratio") >= 1.5) &
        (F.col("price_drop_ratio") <= 0.75),
        1
    ).otherwise(0)
)

sawtooth = price_changes.filter(F.col("is_sawtooth") == 1)

sawtooth.cache()
sawtooth.createOrReplaceTempView("sawtooth_anomalies")

print("Sawtooth anomaly detection complete.")
print("Total anomalies detected:", sawtooth.count())
print("\nSample anomalies:")
sawtooth.select(
    "startingAirport", "destinationAirport", "flightDate",
    "searchDate", "prev_fare", "totalFare", "next_fare",
    "price_jump_ratio", "price_drop_ratio", "airline"
).show(10, truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 4 - E2-M3 Subtask 5: Cross-reference with complaint data
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

complaints = spark.table("flight_db.airline_complaints")

anomaly_by_airline = spark.sql("""
    SELECT
        airline,
        COUNT(*)                        AS anomaly_count,
        ROUND(AVG(price_jump_ratio), 4) AS avg_jump_ratio,
        ROUND(MAX(price_jump_ratio), 4) AS max_jump_ratio,
        COUNT(DISTINCT CONCAT(startingAirport, destinationAirport, flightDate)) AS affected_flights
    FROM sawtooth_anomalies
    GROUP BY airline
    ORDER BY anomaly_count DESC
""")

cross_ref = anomaly_by_airline.join(
    complaints,
    anomaly_by_airline.airline == complaints.airline,
    how="left"
).drop(complaints.airline)

cross_ref.cache()
cross_ref.createOrReplaceTempView("anomaly_complaint_crossref")

print("Cross-reference: Anomaly Detection + Trustpilot Complaints")
cross_ref.show(20, truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 5 - E2-M4 Subtasks 6 & 7: Time-series chart
# Interpreter: %spark.sql
# Chart type: Line | Keys: searchDate | Values: avg_fare (AVG) | Groups: airline
# ------------------------------------------------------------

# SELECT
#     airline,
#     searchDate,
#     ROUND(AVG(totalFare), 2)        AS avg_fare,
#     ROUND(AVG(price_jump_ratio), 4) AS avg_jump_ratio,
#     COUNT(*)                         AS anomaly_count
# FROM sawtooth_anomalies
# GROUP BY airline, searchDate
# ORDER BY airline, searchDate ASC


# ------------------------------------------------------------
# PARAGRAPH 6 - E2-M4 Subtask 7: Anomaly windows by severity
# Interpreter: %spark.sql
# Chart type: Bar | Keys: searchDate | Values: avg_jump_ratio (AVG) | Groups: airline
# ------------------------------------------------------------

# SELECT
#     airline,
#     searchDate,
#     ROUND(AVG(totalFare), 2)        AS avg_fare,
#     ROUND(AVG(price_jump_ratio), 4) AS avg_jump_ratio,
#     COUNT(*)                         AS anomaly_count,
#     CASE
#         WHEN AVG(price_jump_ratio) >= 3.0 THEN 'SEVERE'
#         WHEN AVG(price_jump_ratio) >= 2.0 THEN 'HIGH'
#         ELSE 'MODERATE'
#     END AS severity_label
# FROM sawtooth_anomalies
# GROUP BY airline, searchDate
# HAVING AVG(price_jump_ratio) >= 2.0
# ORDER BY avg_jump_ratio DESC
# LIMIT 50


# ------------------------------------------------------------
# PARAGRAPH 7 - E2-M4 Subtask 8: Top flagged airlines table
# Interpreter: %spark.sql
# Chart type: Table view only
# ------------------------------------------------------------

# SELECT
#     airline,
#     anomaly_count,
#     avg_jump_ratio,
#     max_jump_ratio,
#     affected_flights,
#     trustpilot_score,
#     total_reviews,
#     source
# FROM anomaly_complaint_crossref
# ORDER BY anomaly_count DESC


# ------------------------------------------------------------
# PARAGRAPH 8 - E2-M4 Subtask 9: Filter by airline
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

AIRLINE = z.select("Select Airline", [
    ("Delta", "Delta"),
    ("American Airlines", "American Airlines"),
    ("United", "United"),
    ("Frontier Airlines", "Frontier Airlines"),
    ("Spirit Airlines", "Spirit Airlines"),
    ("JetBlue Airways", "JetBlue Airways"),
    ("Alaska Airlines", "Alaska Airlines")
], "Delta")

filtered = spark.sql(f"""
    SELECT
        startingAirport,
        destinationAirport,
        flightDate,
        searchDate,
        ROUND(prev_fare, 2)        AS prev_fare,
        ROUND(totalFare, 2)        AS fare_at_peak,
        ROUND(next_fare, 2)        AS next_fare,
        ROUND(price_jump_ratio, 4) AS jump_ratio,
        ROUND(price_drop_ratio, 4) AS drop_ratio
    FROM sawtooth_anomalies
    WHERE airline = '{AIRLINE}'
    ORDER BY price_jump_ratio DESC
    LIMIT 50
""")

filtered.createOrReplaceTempView("filtered_anomalies")
print(f"Top 50 sawtooth anomalies for: {AIRLINE}")
filtered.show(20, truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 9 - E2-M4 Subtask 10: Summary statistics
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

total_flights = spark.sql(
    "SELECT COUNT(DISTINCT CONCAT(startingAirport, destinationAirport, flightDate)) FROM flight_db.itineraries"
).collect()[0][0]

total_anomalies = spark.sql(
    "SELECT COUNT(*) FROM sawtooth_anomalies"
).collect()[0][0]

affected_flights = spark.sql(
    "SELECT COUNT(DISTINCT CONCAT(startingAirport, destinationAirport, flightDate)) FROM sawtooth_anomalies"
).collect()[0][0]

pct_affected = round((affected_flights / total_flights) * 100, 2)

print("=" * 60)
print("E2-M4 Ghost Fare Monitoring — Summary Statistics")
print("=" * 60)
print(f"Total anomalies detected      : {total_anomalies:,}")
print(f"Total unique flights analyzed : {total_flights:,}")
print(f"Flights with anomalies        : {affected_flights:,}")
print(f"Percentage of flights affected: {pct_affected}%")
print("=" * 60)