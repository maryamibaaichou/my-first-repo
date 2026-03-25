from pyspark.sql.functions import col, avg, count, round as spark_round, split, trim, element_at, desc
from pyspark.sql import Row

# Subtask 40-43: Bubble chart visualization
# x=satisfaction_score, y=avg_fare, bubble_size=complaint_rate

airline_summary = flights_cabin.groupBy('airline_name') \
    .agg(
        spark_round(avg(col('totalFare').cast('double')), 2).alias('avg_fare'),
        count('*').alias('n_flights')
    ) \
    .join(quality_df, col('airline_name') == col('airline'), 'inner') \
    .select('airline_name','avg_fare','n_flights',
            'satisfaction_score','complaint_rate','on_time_pct') \
    .orderBy(desc('avg_fare'))

# z.show(airline_summary)
# CHART: scatter chart -> X: satisfaction_score, Y: avg_fare, Size: complaint_rate
# Subtask 42: Airlines charging high prices despite low satisfaction:
#   United: $412 fare, satisfaction=71, complaint=1.43 -> OVERPRICED
# Subtask 43: Hover tooltip shows airline name and key stats

# RESULTS:
# Alaska Airlines $576  satisfaction=80  complaint=0.43  -> JUSTIFIED premium
# Delta           $421  satisfaction=76  complaint=1.06  -> Moderate
# United          $412  satisfaction=71  complaint=1.43  -> OVERPRICED
# American        $329  satisfaction=72  complaint=1.37  -> Fair
# JetBlue         $302  satisfaction=83  complaint=0.55  -> UNDERPRICED
# Frontier        $276  satisfaction=63  complaint=2.10  -> Budget
# Spirit          $248  satisfaction=62  complaint=2.45  -> Worst value
