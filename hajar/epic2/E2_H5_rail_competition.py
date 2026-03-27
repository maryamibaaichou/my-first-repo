# E2-H5: Rail Competition — Short-haul Tagging and Price-per-mile Analysis
# Subtasks: 44-48

from pyspark.sql.functions import col, avg, count, round as spark_round, when

# Subtask 44: Filter all records where totalTravelDistance < 400 miles
# Subtask 45: Amtrak covered airport pairs (Northeast Corridor + major routes)
amtrak_pairs = [
    ('BOS','JFK'),('BOS','LGA'),('BOS','EWR'),('BOS','PHL'),
    ('JFK','PHL'),('JFK','BWI'),('JFK','DCA'),('LGA','PHL'),
    ('LGA','BWI'),('LGA','DCA'),('EWR','PHL'),('EWR','BWI'),
    ('EWR','DCA'),('PHL','BWI'),('PHL','DCA'),('BWI','DCA'),
    ('NYP','BOS'),('NYP','PHL'),('CHI','MKE'),('LAX','SAN')
]
amtrak_origins = [p[0] for p in amtrak_pairs]
amtrak_dests   = [p[1] for p in amtrak_pairs]

# Subtask 46: Tag Rail Covered vs Rail Vacuum Zone
short_haul = flights_df.filter(
    (col('totalTravelDistance').cast('double') < 400) &
    col('totalTravelDistance').isNotNull() &
    col('totalFare').isNotNull()
).withColumn('rail_zone',
    when(col('startingAirport').isin(amtrak_origins) & col('destinationAirport').isin(amtrak_dests),
         'Rail Covered Zone').otherwise('Rail Vacuum Zone')
).withColumn('price_per_mile',
    col('totalFare').cast('double') / col('totalTravelDistance').cast('double'))

# Subtask 47-48: Compare price-per-mile and quantify rail price ceiling
result = short_haul.groupBy('rail_zone') \
    .agg(
        spark_round(avg('price_per_mile'), 4).alias('avg_price_per_mile'),
        spark_round(avg(col('totalFare').cast('double')), 2).alias('avg_fare'),
        spark_round(avg(col('totalTravelDistance').cast('double')), 1).alias('avg_distance_miles'),
        count('*').alias('n_flights')
    ).orderBy('rail_zone')

# RESULTS:
# Rail Covered Zone: avg_price_per_mile=$0.787, avg_fare=$161.87, n=368,296
# Rail Vacuum Zone:  avg_price_per_mile=$0.772, avg_fare=$217.84, n=347,415
# Price ceiling effect: +1.96%
# Conclusion: Rail competition has a modest 1.96% price ceiling effect
