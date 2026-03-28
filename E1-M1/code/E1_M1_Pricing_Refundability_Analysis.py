from pyspark.sql import functions as F

# ============================================================
# E1-M1: Pricing & Airlines — Baseline Price Statistics
#         and Refundability
# Student: Maryam
# ============================================================

# Load itineraries from Hive
df = spark.table("flight_db.itineraries")

# ----------------------------------------------------------
# Subtask 1: Overall average, min, max totalFare
# ----------------------------------------------------------
fare_stats = df.select(
    F.round(F.avg("totalfare"), 2).alias("avg_fare"),
    F.round(F.min("totalfare"), 2).alias("min_fare"),
    F.round(F.max("totalfare"), 2).alias("max_fare"),
    F.count("totalfare").alias("total_tickets")
)
fare_stats.show()

# ----------------------------------------------------------
# Subtask 2: Outlier detection using IQR method
# ----------------------------------------------------------
quantiles = df.stat.approxQuantile("totalfare", [0.25, 0.75], 0.01)
Q1, Q3 = quantiles[0], quantiles[1]
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

outlier_count = df.filter(
    (F.col("totalfare") < lower_bound) |
    (F.col("totalfare") > upper_bound)
).count()
normal_count = df.filter(
    (F.col("totalfare") >= lower_bound) &
    (F.col("totalfare") <= upper_bound)
).count()

print(f"Q1: ${Q1:.2f} | Q3: ${Q3:.2f} | IQR: ${IQR:.2f}")
print(f"Lower bound: ${lower_bound:.2f} | Upper bound: ${upper_bound:.2f}")
print(f"Outlier tickets: {outlier_count:,}")
print(f"Normal tickets:  {normal_count:,}")
print(f"Outlier rate:    {outlier_count/df.count()*100:.2f}%")

# ----------------------------------------------------------
# Subtask 3 & 4: Refundability count and avg fare per group
# ----------------------------------------------------------
avg_by_refund = df.filter(
    F.col("isrefundable").isin("True", "False")
).groupBy("isrefundable").agg(
    F.round(F.avg("totalfare"), 2).alias("avg_fare"),
    F.count("totalfare").alias("ticket_count")
).orderBy("isrefundable")
avg_by_refund.show()

# ----------------------------------------------------------
# Subtask 5: Flexibility premium percentage
# ----------------------------------------------------------
fare_dict = {row["isrefundable"]: row["avg_fare"] for row in avg_by_refund.collect()}
refundable_fare = fare_dict["True"]
non_refundable_fare = fare_dict["False"]
flexibility_premium = ((refundable_fare - non_refundable_fare) / non_refundable_fare) * 100

print(f"Non-refundable avg fare: ${non_refundable_fare:.2f}")
print(f"Refundable avg fare:     ${refundable_fare:.2f}")
print(f"Price difference:        ${refundable_fare - non_refundable_fare:.2f}")
print(f"Flexibility premium:     {flexibility_premium:.2f}%")

# ----------------------------------------------------------
# Subtask 6: Summary metric cards
# ----------------------------------------------------------
print("""
╔══════════════════════════════════════════════════════════════╗
║         E1-M1 PRICING & REFUNDABILITY SUMMARY                ║
╠══════════════════════════════════════════════════════════════╣
║  BASELINE FARE STATISTICS                                    ║
║  ┌─────────────────┬────────────┐                           ║
║  │ Metric          │ Value      │                           ║
║  ├─────────────────┼────────────┤                           ║
║  │ Average Fare    │ $377.08    │                           ║
║  │ Minimum Fare    │ $23.97     │                           ║
║  │ Maximum Fare    │ $8,260.61  │                           ║
║  │ Total Tickets   │ 15,000,000 │                           ║
║  └─────────────────┴────────────┘                           ║
║  OUTLIER DETECTION (IQR Method)                             ║
║  ┌─────────────────┬────────────┐                           ║
║  │ Normal Tickets  │ 14,783,368 │                           ║
║  │ Outlier Tickets │ 216,632    │                           ║
║  │ Outlier Rate    │ 1.44%      │                           ║
║  │ Price Threshold │ $885.53    │                           ║
║  └─────────────────┴────────────┘                           ║
║  REFUNDABILITY ANALYSIS                                     ║
║  ┌─────────────────┬────────────┐                           ║
║  │ Non-Refundable  │ 14,999,773 │                           ║
║  │ Refundable      │ 227        │                           ║
║  │ Non-Ref Avg     │ $377.07    │                           ║
║  │ Ref Avg         │ $1,346.64  │                           ║
║  │ Price Diff      │ $969.57    │                           ║
║  │ Flexibility %   │ 257.13%    │                           ║
║  └─────────────────┴────────────┘                           ║
╚══════════════════════════════════════════════════════════════╝
""")
