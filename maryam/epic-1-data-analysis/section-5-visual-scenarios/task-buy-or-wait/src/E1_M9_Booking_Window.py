%pyspark
from pyspark.sql import functions as F

raw = spark.read \
    .option("header", "true") \
    .option("inferSchema", "true") \
    .csv("hdfs://node-master:9000/user/mary/flight/itineraries/")

booking = raw.filter(
    F.col("searchDate").isNotNull() &
    F.col("flightDate").isNotNull() &
    F.col("startingAirport").isNotNull() &
    F.col("destinationAirport").isNotNull() &
    F.col("totalFare").isNotNull() &
    (F.col("totalFare") > 0)
).select(
    F.concat(
        F.col("startingAirport"),
        F.lit(" -> "),
        F.col("destinationAirport")
    ).alias("route"),
    F.col("startingAirport"),
    F.col("destinationAirport"),
    F.datediff(
        F.col("flightDate"),
        F.col("searchDate")
    ).alias("booking_window_days"),
    F.col("totalFare")
).filter(
    (F.col("booking_window_days") >= 1) &
    (F.col("booking_window_days") <= 60)
)

agg = booking.groupBy("route", "startingAirport", "destinationAirport", "booking_window_days").agg(
    F.round(F.avg("totalFare"), 2).alias("avg_fare"),
    F.count("*").alias("sample_count")
).orderBy("route", "booking_window_days")

agg.cache()
agg.createOrReplaceTempView("booking_window_data")

print("Aggregation complete.")
print("Total route-day combinations:", agg.count())


# ============================================================


%pyspark
from pyspark.sql import functions as F
from pyspark.sql.window import Window

ROUTE = z.select("Select Route", [
    ("LGA -> LAX", "LGA -> LAX"),
    ("LAX -> LGA", "LAX -> LGA"),
    ("LAX -> BOS", "LAX -> BOS"),
    ("LAX -> ATL", "LAX -> ATL"),
    ("LAX -> JFK", "LAX -> JFK"),
    ("BOS -> LAX", "BOS -> LAX"),
    ("ATL -> LAX", "ATL -> LAX"),
    ("LAX -> EWR", "LAX -> EWR"),
    ("JFK -> LAX", "JFK -> LAX"),
    ("LAX -> CLT", "LAX -> CLT"),
    ("EWR -> LAX", "EWR -> LAX"),
    ("LAX -> DTW", "LAX -> DTW"),
    ("CLT -> LAX", "CLT -> LAX"),
    ("DFW -> LAX", "DFW -> LAX"),
    ("ORD -> LGA", "ORD -> LGA"),
    ("DTW -> LAX", "DTW -> LAX"),
    ("SFO -> LGA", "SFO -> LGA"),
    ("LGA -> ORD", "LGA -> ORD"),
    ("LAX -> ORD", "LAX -> ORD"),
    ("BOS -> ATL", "BOS -> ATL")
], "LGA -> LAX")

route_df = spark.sql(f"""
    SELECT
        booking_window_days,
        avg_fare,
        sample_count
    FROM booking_window_data
    WHERE route = '{ROUTE}'
    ORDER BY booking_window_days ASC
""")

count = route_df.count()

if count == 0:
    print(f"No data found for route: {ROUTE}")
else:
    cheapest = route_df.orderBy(F.col("avg_fare").asc()).first()

    w = Window.orderBy("booking_window_days")
    annotated = route_df.withColumn(
        "prev_fare", F.lag("avg_fare", 1).over(w)
    ).withColumn(
        "pct_change", F.round(
            (F.col("avg_fare") - F.col("prev_fare")) / F.col("prev_fare") * 100, 2
        )
    )

    sharp_rise = annotated.filter(
        (F.col("pct_change") > 3) &
        (F.col("booking_window_days") > cheapest["booking_window_days"])
    ).orderBy(F.col("booking_window_days").asc()).first()

    annotated.createOrReplaceTempView("route_booking_window")

    print(f"Route                  : {ROUTE}")
    print(f"Booking window days    : {count}")
    print(f"\nCheapest booking day   : Day {cheapest['booking_window_days']} at ${cheapest['avg_fare']}")

    if sharp_rise:
        print(f"Sharp price rise at    : Day {sharp_rise['booking_window_days']} ({sharp_rise['pct_change']}% increase)")
    else:
        print("Sharp price rise       : Not detected within range")


# ============================================================


%spark.sql
SELECT
    booking_window_days,
    avg_fare,
    pct_change
FROM route_booking_window
ORDER BY booking_window_days ASC


# ============================================================


%spark.sql
SELECT
    booking_window_days,
    avg_fare,
    CASE
        WHEN avg_fare = (SELECT MIN(avg_fare) FROM route_booking_window)
        THEN 'Cheapest Day'
        WHEN booking_window_days = (
            SELECT MIN(booking_window_days)
            FROM route_booking_window
            WHERE pct_change > 3
            AND booking_window_days > (
                SELECT booking_window_days
                FROM route_booking_window
                WHERE avg_fare = (SELECT MIN(avg_fare) FROM route_booking_window)
                LIMIT 1
            )
        )
        THEN 'Sharp Price Rise'
        ELSE NULL
    END AS annotation
FROM route_booking_window
ORDER BY booking_window_days ASC
