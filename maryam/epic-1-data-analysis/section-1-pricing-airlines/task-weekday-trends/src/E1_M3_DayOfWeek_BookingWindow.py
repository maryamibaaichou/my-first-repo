from pyspark.sql import functions as F

df = spark.table("flight_db.itineraries")

# Subtask 1 & 2: Flight count per day of week + bar chart
flights_by_day = df.filter(
    F.col("flightdate").isNotNull() &
    (F.col("flightdate") != "flightDate")
).withColumn(
    "day_of_week",
    F.date_format(F.to_date(F.col("flightdate"), "yyyy-MM-dd"), "EEEE")
).withColumn(
    "day_num",
    F.dayofweek(F.to_date(F.col("flightdate"), "yyyy-MM-dd"))
).groupBy("day_num", "day_of_week").agg(
    F.count("*").alias("flight_count")
).orderBy("day_num")

flights_by_day.show(truncate=False)
z.show(flights_by_day)

# Subtask 3 & 4: Booking window + avg fare per day
booking_window = df.filter(
    F.col("flightdate").isNotNull() &
    F.col("searchdate").isNotNull() &
    (F.col("flightdate") != "flightDate") &
    (F.col("searchdate") != "searchDate")
).withColumn(
    "booking_window_days",
    F.datediff(
        F.to_date(F.col("flightdate"), "yyyy-MM-dd"),
        F.to_date(F.col("searchdate"), "yyyy-MM-dd")
    )
).filter(
    (F.col("booking_window_days") >= 0) &
    (F.col("booking_window_days") <= 365)
).groupBy("booking_window_days").agg(
    F.round(F.avg("totalfare"), 2).alias("avg_fare"),
    F.count("*").alias("flight_count")
).orderBy("booking_window_days")

booking_window.show(50, truncate=False)

# Subtask 5: Find price spike day
spike = booking_window.orderBy(F.desc("avg_fare")).limit(1)
spike.show()
booking_window.filter(F.col("booking_window_days") <= 30).orderBy("booking_window_days").show(30)

# Subtask 6: Line chart
line_data = booking_window.filter(
    F.col("booking_window_days") <= 180
).orderBy("booking_window_days")
z.show(line_data)

# Summary cards
print("""
╔══════════════════════════════════════════════════════════════╗
║       E1-M3 DAY OF WEEK & BOOKING WINDOW SUMMARY             ║
╠══════════════════════════════════════════════════════════════╣
║  FLIGHT VOLUME BY DAY OF WEEK                                ║
║  Tuesday is busiest: 2,352,561 flights                       ║
║  Sunday is least busy: 1,920,827 flights                     ║
╠══════════════════════════════════════════════════════════════╣
║  BOOKING WINDOW INSIGHTS                                     ║
║  Price Spike Day         : 57 days before departure          ║
║  Price at Spike          : $399.99                           ║
║  Cheapest Booking Window : 10 days before departure          ║
║  Cheapest Avg Fare       : $349.43                           ║
║  Last Minute (1 day)     : $380.91                           ║
║  RECOMMENDATION: Book 10 days before for lowest fare         ║
╚══════════════════════════════════════════════════════════════╝
""")