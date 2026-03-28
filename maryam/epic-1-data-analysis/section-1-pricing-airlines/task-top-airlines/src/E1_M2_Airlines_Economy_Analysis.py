%pyspark
from pyspark.sql import functions as F

# Load data
df = spark.table("flight_db.itineraries")

# Extract first airline from multi-segment flights
df_clean = df.filter(
    F.col("segmentsairlinename").isNotNull() &
    (F.col("segmentsairlinename") != "segmentsAirlineName")
).withColumn(
    "airline",
    F.split(F.col("segmentsairlinename"), "\|\|").getItem(0)
)

# Subtask 1 & 2: Top 15 airlines by flight count and avg fare
top15_airlines = df_clean.groupBy("airline").agg(
    F.count("*").alias("flight_count"),
    F.round(F.avg("totalfare"), 2).alias("avg_fare")
).orderBy(F.desc("flight_count")).limit(15)
top15_airlines.show(truncate=False)

# Subtask 3: Display as bar chart
z.show(top15_airlines)

# Subtask 4 & 5: Basic vs Standard Economy
economy_counts = df.filter(
    F.col("isbasiceconomy").isin("True", "False")
).groupBy("isbasiceconomy").agg(
    F.count("*").alias("flight_count")
).orderBy("isbasiceconomy")
economy_counts.show()

total = df.filter(F.col("isbasiceconomy").isin("True", "False")).count()
rows = economy_counts.collect()
for row in rows:
    label = "Basic Economy" if row["isbasiceconomy"] == "True" else "Standard Economy"
    pct = row["flight_count"] / total * 100
    print(f"{label}: {row['flight_count']:,} ({pct:.2f}%)")
