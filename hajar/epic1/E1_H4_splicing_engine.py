from pyspark.sql import SparkSession
from pyspark.sql.functions import col, split, trim, element_at, to_timestamp, unix_timestamp, desc
from pyspark.sql.types import DoubleType

spark = SparkSession.builder \
    .appName("FlightSplicingEngine") \
    .config("spark.driver.memory", "8g") \
    .config("spark.sql.shuffle.partitions", "20") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

flights_df = spark.read.csv(
    "hdfs://localhost:9000/data/aviation/flights/itineraries_sample.csv",
    header=True, inferSchema=True
)

# Get all unique flight dates
dates = [row[0] for row in flights_df.select("flightDate").distinct().collect()]
print(f"Total dates to process: {len(dates)}")

all_results = []

for flight_date in dates:
    daily = flights_df.filter(
        (col("flightDate") == flight_date) & (col("isNonStop") == True)
    ).withColumn(
        "dep_time",
        to_timestamp(trim(element_at(split(col("segmentsDepartureTimeRaw"), r"\|\|"), 1)))
    ).withColumn(
        "arr_time",
        to_timestamp(trim(element_at(split(col("segmentsArrivalTimeRaw"), r"\|\|"), -1)))
    ).withColumn(
        "airline",
        trim(element_at(split(col("segmentsAirlineName"), r"\|\|"), 1))
    ).select(
        "flightDate", "startingAirport", "destinationAirport",
        "totalFare", "isNonStop", "dep_time", "arr_time", "airline"
    ).cache()

    leg1 = daily.alias("leg1")
    leg2 = daily.alias("leg2")

    spliced = leg1.join(
        leg2,
        (col("leg1.destinationAirport") == col("leg2.startingAirport")) &
        (col("leg1.startingAirport") != col("leg2.destinationAirport"))
    ).withColumn(
        "layover_minutes",
        (unix_timestamp(col("leg2.dep_time")) - unix_timestamp(col("leg1.arr_time"))) / 60
    ).filter(
        (col("layover_minutes") >= 90) & (col("layover_minutes") <= 480)
    ).withColumn(
        "total_spliced_fare",
        col("leg1.totalFare").cast(DoubleType()) + col("leg2.totalFare").cast(DoubleType())
    )

    direct = daily.filter(col("isNonStop") == True).select(
        col("startingAirport").alias("d_origin"),
        col("destinationAirport").alias("d_dest"),
        col("totalFare").cast(DoubleType()).alias("direct_fare")
    )

    result = spliced.join(
        direct,
        (col("leg1.startingAirport") == col("d_origin")) &
        (col("leg2.destinationAirport") == col("d_dest")),
        "inner"
    ).withColumn(
        "savings", col("direct_fare") - col("total_spliced_fare")
    ).filter(
        col("savings") > 0
    ).select(
        col("leg1.startingAirport").alias("origin"),
        col("leg1.destinationAirport").alias("connect_via"),
        col("leg2.destinationAirport").alias("destination"),
        col("leg1.airline").alias("airline_leg1"),
        col("leg2.airline").alias("airline_leg2"),
        col("total_spliced_fare"),
        col("direct_fare"),
        col("savings"),
        col("layover_minutes")
    ).limit(10)

    rows = result.collect()
    all_results.extend(rows)

    daily.unpersist()

    print(f"Processed {flight_date}, found {len(rows)} savings opportunities")

print(f"\nTotal savings opportunities found: {len(all_results)}")

for row in sorted(all_results, key=lambda x: x.savings, reverse=True)[:20]:
    print(row)

spark.stop()
