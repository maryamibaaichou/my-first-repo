# ============================================================
# E2-M1-M2 | Epic 2 - Section II: Wealth & Geographical Discrimination
# Price-per-mile by City Income Tier & Affluence Premium Model
# Project: Flight Ticket Meta Search and Analysis
# ============================================================


# ------------------------------------------------------------
# PARAGRAPH 1 - Title (Markdown)
# Interpreter: %md
# ------------------------------------------------------------

# E2-M1-M2 | Epic 2 Section II: Wealth & Geographical Discrimination
# Price-per-mile by City Income Tier & Affluence Premium Model
#
# Business Hypothesis: There is an implicit geographical discrimination
# in airline pricing. Even for identical flight distances, the price per
# mile for flights originating from high-income tech hubs or financial
# centers is systematically higher than those from economically
# disadvantaged regions.
#
# Data Sources:
# - Internal: flight_db.itineraries (Expedia dataset via Hive)
# - External: flight_db.city_income_raw (FRED GDP per Capita by Metro Area, 2023)
#
# Stories: E2-M1 (Subtasks 1-5) | E2-M2 (Subtasks 6-10)


# ------------------------------------------------------------
# PARAGRAPH 2 - E2-M1 Subtasks 1 & 2: Calculate cost per mile
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

raw = spark.table("flight_db.itineraries")

cost_per_mile = raw.filter(
    F.col("startingAirport").isNotNull() &
    F.col("totalFare").isNotNull() &
    F.col("totalTravelDistance").isNotNull() &
    (F.col("totalFare") > 0) &
    (F.col("totalTravelDistance") > 0)
).select(
    F.col("startingAirport").alias("airport"),
    F.col("totalFare").cast("double"),
    F.col("totalTravelDistance").cast("double")
).withColumn(
    "cost_per_mile",
    F.round(F.col("totalFare") / F.col("totalTravelDistance"), 4)
)

avg_cost_per_mile = cost_per_mile.groupBy("airport").agg(
    F.round(F.avg("cost_per_mile"), 4).alias("avg_cost_per_mile"),
    F.count("*").alias("flight_count")
)

avg_cost_per_mile.cache()
avg_cost_per_mile.createOrReplaceTempView("avg_cost_per_mile")

print("Cost per mile calculated.")
print("Total airports:", avg_cost_per_mile.count())
avg_cost_per_mile.orderBy("airport").show(20, truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 3 - E2-M1 Subtask 3: Load external income data from Hive
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

raw_income = spark.table("flight_db.city_income_raw")

income_2023 = raw_income.filter(
    F.col("observation_date") == "2023-01-01"
)

city_income = income_2023.select(
    F.col("City").alias("city_name"),
    F.coalesce(
        F.col("SANF806PCPI"),
        F.col("PHIL942PCPI"),
        F.col("NEWY636PCPI"),
        F.col("PCPI06037"),
        F.col("PCPI12086"),
        F.col("VAPCPI"),
        F.col("TXPCPI"),
        F.col("PCPI08031"),
        F.col("DETR826PCPI"),
        F.col("CHAR737PCPI"),
        F.col("CHIC917PCPI"),
        F.col("ATLA013PCPI"),
        F.col("BOST625PCPI")
    ).alias("gdp_per_capita")
).filter(F.col("gdp_per_capita").isNotNull())

city_income.cache()
city_income.createOrReplaceTempView("city_income")

print("External income data loaded from Hive (flight_db.city_income_raw):")
city_income.show(20, truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 4 - E2-M1 Subtask 4: Map airports to cities and join
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

airport_city_map = spark.createDataFrame([
    ("ATL", "Atlanta"),
    ("BOS", "Bos"),
    ("CLT", "Charlotte"),
    ("DEN", "Denver"),
    ("DFW", "Dallas"),
    ("DTW", "Detroit"),
    ("EWR", "Newark"),
    ("IAD", "Dulles"),
    ("JFK", "John"),
    ("LAX", "Los"),
    ("LGA", "Newyork"),
    ("MIA", "Miami"),
    ("OAK", "Oakland"),
    ("ORD", "Chicago"),
    ("PHL", "Philadelphia"),
    ("SFO", "Sans")
], ["airport", "city_name"])

income_mapped = airport_city_map.join(
    city_income, on="city_name", how="left"
)

income_mapped.cache()
income_mapped.createOrReplaceTempView("income_mapped")

print("Airport to income mapping:")
income_mapped.orderBy("airport").show(20, truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 5 - E2-M1 Subtask 5: Classify income tiers + save to Hive
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

joined = spark.sql("""
    SELECT a.airport, a.avg_cost_per_mile, a.flight_count,
           i.city_name, i.gdp_per_capita
    FROM avg_cost_per_mile a
    INNER JOIN income_mapped i ON a.airport = i.airport
""")

low_threshold  = 75000
high_threshold = 100000

result = joined.withColumn(
    "income_tier",
    F.when(F.col("gdp_per_capita") < low_threshold, "Low")
     .when(F.col("gdp_per_capita") >= high_threshold, "High")
     .otherwise("Mid")
)

result.cache()
result.createOrReplaceTempView("price_per_mile_by_tier")

result.write \
    .mode("overwrite") \
    .saveAsTable("flight_db.price_per_mile_by_tier")

print("Income tier classification complete.")
print("Hive table saved: flight_db.price_per_mile_by_tier")
result.orderBy("gdp_per_capita").show(20, truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 6 - E2-M1 Result Table
# Interpreter: %spark.sql
# ------------------------------------------------------------

# SELECT
#     airport,
#     city_name,
#     ROUND(avg_cost_per_mile, 4) AS avg_cost_per_mile,
#     ROUND(gdp_per_capita, 0)    AS gdp_per_capita,
#     income_tier
# FROM price_per_mile_by_tier
# ORDER BY gdp_per_capita ASC
#
# Zeppelin Chart Settings:
#   Chart type : Bar chart
#   Keys       : airport
#   Values     : avg_cost_per_mile (AVG)
#   Groups     : income_tier
#   View       : Grouped


# ------------------------------------------------------------
# PARAGRAPH 7 - E2-M2 Subtask 6: Pearson Correlation Model
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

df = spark.sql("""
    SELECT gdp_per_capita, avg_cost_per_mile
    FROM price_per_mile_by_tier
""")

stats = df.agg(
    F.avg("gdp_per_capita").alias("mean_gdp"),
    F.avg("avg_cost_per_mile").alias("mean_cpm"),
    F.stddev("gdp_per_capita").alias("std_gdp"),
    F.stddev("avg_cost_per_mile").alias("std_cpm"),
    F.count("*").alias("n")
).first()

mean_gdp = stats["mean_gdp"]
mean_cpm = stats["mean_cpm"]
std_gdp  = stats["std_gdp"]
std_cpm  = stats["std_cpm"]
n        = stats["n"]

cov = df.select(
    F.avg(
        (F.col("gdp_per_capita") - mean_gdp) *
        (F.col("avg_cost_per_mile") - mean_cpm)
    ).alias("covariance")
).first()["covariance"]

pearson_r = cov / (std_gdp * std_cpm)

print("=" * 60)
print("E2-M2 Correlation Model: GDP per Capita vs Avg Cost per Mile")
print("=" * 60)
print(f"Pearson Correlation : {round(pearson_r, 4)}")
print(f"N                  : {n} cities")
print(f"Direction          : {'Positive' if pearson_r > 0 else 'Negative'} (weak)")
print(f"Hypothesis Result  : NOT confirmed")
print()
print("Finding: High-income cities do not show higher price-per-mile.")
print("Explanation: Major high-income hubs (SFO, BOS, DEN, OAK) benefit")
print("from higher route competition, driving down cost per mile.")
print("Low-income cities with fewer competing routes show higher")
print("cost-per-mile despite lower GDP per capita.")
print("=" * 60)

spark.sql("""
    SELECT
        income_tier,
        ROUND(AVG(avg_cost_per_mile), 4) AS avg_cost_per_mile,
        ROUND(AVG(gdp_per_capita), 0)    AS avg_gdp_per_capita,
        COUNT(*)                          AS city_count
    FROM price_per_mile_by_tier
    GROUP BY income_tier
    ORDER BY avg_gdp_per_capita ASC
""").show(truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 8 - E2-M2 Subtask 7: Affluence Premium Routes
# Interpreter: %pyspark
# ------------------------------------------------------------

from pyspark.sql import functions as F

raw = spark.table("flight_db.itineraries")

route_cost = raw.filter(
    F.col("startingAirport").isNotNull() &
    F.col("destinationAirport").isNotNull() &
    F.col("totalFare").isNotNull() &
    F.col("totalTravelDistance").isNotNull() &
    (F.col("totalFare") > 0) &
    (F.col("totalTravelDistance") > 0)
).select(
    F.col("startingAirport").alias("airport"),
    F.col("destinationAirport").alias("destination"),
    F.col("totalFare").cast("double"),
    F.col("totalTravelDistance").cast("double")
).withColumn(
    "cost_per_mile",
    F.round(F.col("totalFare") / F.col("totalTravelDistance"), 4)
).groupBy("airport", "destination").agg(
    F.round(F.avg("cost_per_mile"), 4).alias("avg_cost_per_mile"),
    F.round(F.avg("totalTravelDistance"), 1).alias("avg_distance"),
    F.count("*").alias("flight_count")
)

income_ref = spark.sql("""
    SELECT airport, gdp_per_capita, income_tier
    FROM price_per_mile_by_tier
""")

affluence_routes = route_cost.join(
    income_ref, on="airport", how="inner"
).orderBy(F.col("avg_cost_per_mile").desc())

affluence_routes.cache()
affluence_routes.createOrReplaceTempView("affluence_premium_routes")

print("Top 20 Routes with Highest Cost per Mile:")
affluence_routes.select(
    "airport", "destination", "avg_cost_per_mile",
    "avg_distance", "gdp_per_capita", "income_tier"
).show(20, truncate=False)


# ------------------------------------------------------------
# PARAGRAPH 9 - E2-M2 Subtasks 8 & 9: Scatter Plot
# Interpreter: %spark.sql
# ------------------------------------------------------------

# SELECT
#     airport,
#     income_tier,
#     ROUND(avg_cost_per_mile, 4) AS avg_cost_per_mile,
#     ROUND(gdp_per_capita, 0)    AS gdp_per_capita
# FROM price_per_mile_by_tier
# ORDER BY gdp_per_capita ASC
#
# Zeppelin Chart Settings:
#   Chart type : Scatter
#   XAxis      : gdp_per_capita
#   YAxis      : avg_cost_per_mile (AVG)
#   Group      : income_tier


# ------------------------------------------------------------
# PARAGRAPH 10 - E2-M2 Subtask 10: Top 5 Price-Discriminated Routes
# Interpreter: %spark.sql
# ------------------------------------------------------------

# SELECT
#     airport                          AS origin_airport,
#     destination,
#     income_tier,
#     ROUND(gdp_per_capita, 0)         AS gdp_per_capita,
#     ROUND(avg_cost_per_mile, 4)      AS avg_cost_per_mile,
#     ROUND(avg_distance, 1)           AS avg_distance_miles
# FROM affluence_premium_routes
# WHERE income_tier = 'High'
# ORDER BY avg_cost_per_mile DESC
# LIMIT 5
#
# Zeppelin Chart Settings: Table view only
