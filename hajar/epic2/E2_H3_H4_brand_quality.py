from pyspark.sql.functions import col, avg, count, round as spark_round, split, trim, element_at, desc
from pyspark.sql import Row

# ACSI + DOT airline quality data (2022)
quality_data = [
    Row(airline='Delta',             satisfaction_score=76, complaint_rate=1.06, on_time_pct=82.3),
    Row(airline='Southwest Airlines',satisfaction_score=75, complaint_rate=0.34, on_time_pct=79.1),
    Row(airline='American Airlines', satisfaction_score=72, complaint_rate=1.37, on_time_pct=77.2),
    Row(airline='United',            satisfaction_score=71, complaint_rate=1.43, on_time_pct=76.8),
    Row(airline='JetBlue Airways',   satisfaction_score=83, complaint_rate=0.55, on_time_pct=74.5),
    Row(airline='Alaska Airlines',   satisfaction_score=80, complaint_rate=0.43, on_time_pct=87.2),
    Row(airline='Frontier Airlines', satisfaction_score=63, complaint_rate=2.10, on_time_pct=65.3),
    Row(airline='Spirit Airlines',   satisfaction_score=62, complaint_rate=2.45, on_time_pct=63.1),
]
quality_df = spark.createDataFrame(quality_data)

flights_cabin = flights_df.withColumn(
    'airline_name', trim(element_at(split(col('segmentsAirlineName'), r'\|\|'), 1))
).withColumn(
    'cabin_class', trim(element_at(split(col('segmentsCabinCode'), r'\|\|'), 1))
)

top_route_pairs = [('LAX','JFK'),('LAX','LGA'),('LAX','BOS'),('LAX','ATL'),('LGA','LAX')]

# E2-H3 Subtask 37: Pricing per airline per route per cabin class
route_cabin = flights_cabin.filter(
    col('startingAirport').isin([r[0] for r in top_route_pairs]) &
    col('destinationAirport').isin([r[1] for r in top_route_pairs])
).groupBy('airline_name','startingAirport','destinationAirport','cabin_class') \
 .agg(
    spark_round(avg(col('totalFare').cast('double')), 2).alias('avg_fare'),
    spark_round(avg(col('baseFare').cast('double')), 2).alias('avg_base_fare'),
    count('*').alias('n_flights')
 ).orderBy('startingAirport','destinationAirport','cabin_class', desc('avg_fare'))

# E2-H3 Subtask 38-39: Join with ACSI quality scores
fare_by_airline = route_cabin.groupBy('airline_name','startingAirport','destinationAirport') \
    .agg(spark_round(avg('avg_fare'), 2).alias('avg_fare'), count('*').alias('n_flights'))

result = fare_by_airline.join(quality_df,
    fare_by_airline.airline_name == quality_df.airline, 'inner') \
    .select('airline_name','startingAirport','destinationAirport',
            'avg_fare','n_flights','satisfaction_score','complaint_rate','on_time_pct') \
    .orderBy(desc('avg_fare'))

# E2-H4: Bubble chart - x=satisfaction_score, y=avg_fare, size=complaint_rate
airline_summary = flights_cabin.groupBy('airline_name') \
    .agg(spark_round(avg(col('totalFare').cast('double')), 2).alias('avg_fare'),
         count('*').alias('n_flights')) \
    .join(quality_df, col('airline_name') == col('airline'), 'inner') \
    .select('airline_name','avg_fare','n_flights','satisfaction_score','complaint_rate','on_time_pct') \
    .orderBy(desc('avg_fare'))

# RESULTS:
# Alaska $576 satisfaction=80 complaint=0.43 JUSTIFIED premium
# JetBlue $302 satisfaction=83 complaint=0.55 UNDERPRICED
# United  $412 satisfaction=71 complaint=1.43 OVERPRICED
# Spirit  $248 satisfaction=62 complaint=2.45 worst value
