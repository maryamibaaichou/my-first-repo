cat > maryam/E1-M4/code/E1_M4_Weekend_HiddenFees.py << 'EOF'
from pyspark.sql import functions as F

df = spark.table("flight_db.itineraries")

# Subtask 1, 2 & 3: Weekend vs Midweek
df_with_day = df.filter(
    F.col("flightdate").isNotNull() &
    (F.col("flightdate") != "flightDate")
).withColumn(
    "flight_day",
    F.date_format(F.to_date(F.col("flightdate"), "yyyy-MM-dd"), "EEEE")
)

friday = df_with_day.filter(F.col("flight_day") == "Friday")
tuesday = df_with_day.filter(F.col("flight_day") == "Tuesday")
fri_avg = friday.agg(F.round(F.avg("totalfare"), 2).alias("avg_fare")).collect()[0]["avg_fare"]
tue_avg = tuesday.agg(F.round(F.avg("totalfare"), 2).alias("avg_fare")).collect()[0]["avg_fare"]
delta = round(fri_avg - tue_avg, 2)
print(f"Friday avg fare:   ${fri_avg}")
print(f"Tuesday avg fare:  ${tue_avg}")
print(f"Delta (Fri - Tue): ${delta}")

# Subtask 4, 5 & 6: Hidden fee analysis
df_economy = df.filter(
    F.col("isbasiceconomy").isin("True", "False") &
    F.col("startingairport").isNotNull() &
    F.col("destinationairport").isNotNull() &
    (F.col("segmentsairlinename") != "segmentsAirlineName")
).withColumn(
    "airline",
    F.split(F.col("segmentsairlinename"), "\|\|").getItem(0)
)

pivot_df = df_economy.groupBy("airline", "isbasiceconomy").agg(
    F.round(F.avg("totalfare"), 2).alias("avg_fare")
).groupBy("airline").pivot("isbasiceconomy", ["False", "True"]).agg(
    F.first("avg_fare")
).withColumnRenamed("False", "standard_avg").withColumnRenamed("True", "basic_avg")

result = pivot_df.filter(
    F.col("standard_avg").isNotNull() &
    F.col("basic_avg").isNotNull()
).withColumn(
    "hidden_fee_gap",
    F.round(F.col("standard_avg") - F.col("basic_avg"), 2)
).orderBy(F.desc("hidden_fee_gap"))

result.show(20, truncate=False)
EOF