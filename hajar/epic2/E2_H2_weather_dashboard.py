from pyspark.sql.functions import col, avg, count, when, round as spark_round, datediff, to_date, lit, substring
from pyspark.sql import SparkSession

# Load weather data
weather_raw = spark.read.csv(
    'hdfs://localhost:9000/data/aviation/weather/weather_data.csv',
    header=True, inferSchema=True
)

weather_pivot = weather_raw \
    .withColumn('date', to_date(substring(col('date'), 1, 10))) \
    .groupBy('airport', 'date') \
    .pivot('datatype', ['PRCP', 'SNOW', 'AWND']) \
    .agg(avg('value')) \
    .withColumn('weather_label',
        when((col('PRCP') > 10) | (col('SNOW') > 0) | (col('AWND') > 15), 'Stormy')
        .otherwise('Clear')
    )

flights_df = spark.read.csv(
    'hdfs://localhost:9000/data/aviation/flights/itineraries_sample.csv',
    header=True, inferSchema=True
)

flights_weather = flights_df \
    .withColumn('flight_date', to_date(col('flightDate'))) \
    .withColumn('search_date', to_date(col('searchDate'))) \
    .withColumn('lead_time_days', datediff(col('flight_date'), col('search_date'))) \
    .withColumn('origin', col('startingAirport'))

joined = flights_weather.join(
    weather_pivot,
    (flights_weather.origin == weather_pivot.airport) &
    (flights_weather.flight_date == weather_pivot.date),
    'inner'
)

# Subtask 30-33: All metrics comparison
comparison = joined.groupBy('weather_label') \
    .agg(
        spark_round(avg(col('totalFare').cast('double')), 2).alias('avg_fare'),
        spark_round(count(when(col('isNonStop') == 'true', 1)) / count('*') * 100, 2).alias('nonstop_pct'),
        spark_round(avg('lead_time_days'), 1).alias('avg_lead_time_days'),
        count('*').alias('n_flights')
    )

# Subtask 33: Percentage differences
stormy = comparison.filter(col('weather_label') == 'Stormy').collect()[0]
clear  = comparison.filter(col('weather_label') == 'Clear').collect()[0]
fare_diff    = round((stormy.avg_fare - clear.avg_fare) / clear.avg_fare * 100, 2)
nonstop_diff = round(stormy.nonstop_pct - clear.nonstop_pct, 2)
lead_diff    = round(stormy.avg_lead_time_days - clear.avg_lead_time_days, 1)
print(f'Fare premium on stormy days:   +{fare_diff}%')
print(f'Nonstop flight reduction:       {nonstop_diff}%')
print(f'Lead time difference (days):    {lead_diff} days')

# Subtask 34 & 35: Grouped bar chart - all 3 metrics side by side
fare_data    = comparison.select(col('weather_label'), col('avg_fare').alias('value'),           lit('Avg Fare ($)').alias('metric'))
nonstop_data = comparison.select(col('weather_label'), col('nonstop_pct').alias('value'),        lit('Nonstop %').alias('metric'))
lead_data    = comparison.select(col('weather_label'), col('avg_lead_time_days').alias('value'), lit('Lead Time (days)').alias('metric'))
all_metrics  = fare_data.union(nonstop_data).union(lead_data)
# z.show(all_metrics)
# CHART: bar chart -> Keys: metric + weather_label, Values: value
# RESULTS:
# Clear:  avg_fare=392.49, nonstop_pct=32.28%, lead_time=28.3 days
# Stormy: avg_fare=433.26, nonstop_pct=29.73%, lead_time=23.2 days
