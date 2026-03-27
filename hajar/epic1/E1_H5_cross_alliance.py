# E1-H5: Cross-Alliance Frankenstein Routes
# Subtasks: 22-25

from pyspark.sql.functions import col, when, round as spark_round, desc
from pyspark.sql import Row
import subprocess

# Load Hajar's E1-H4 splicing engine results
output = subprocess.run(
    ['grep', 'Row(origin', '/home/haji/splicing_output.txt'],
    capture_output=True, text=True
).stdout.strip().split('\n')

results_data = []
for line in output:
    try:
        r = eval(line)
        results_data.append(r)
    except:
        continue

results_df = spark.createDataFrame(results_data)

# Subtask 22: Tag legacy vs budget airlines
legacy = ['Delta', 'United', 'American Airlines', 'Alaska Airlines']

cross_alliance = results_df \
    .withColumn('leg1_type', when(col('airline_leg1').isin(legacy), 'Legacy').otherwise('Budget')) \
    .withColumn('leg2_type', when(col('airline_leg2').isin(legacy), 'Legacy').otherwise('Budget')) \
    .filter(col('leg1_type') != col('leg2_type')) \
    .select(
        'origin', 'connect_via', 'destination',
        'airline_leg1', 'leg1_type',
        'airline_leg2', 'leg2_type',
        'total_spliced_fare', 'direct_fare', 'savings', 'layover_minutes'
    ).orderBy(desc('savings'))

# RESULTS:
# 2 cross-alliance routes found across all 95 dates
# PHL->CLT->ATL: Frontier(Budget) + American(Legacy) = save $1,126
# Conclusion: Airlines price their direct first-class routes at extreme
# premiums compared to budget-carrier connections
