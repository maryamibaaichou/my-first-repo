# E2-H1: Severe Weather - Identify weather dates and label flight records
# Subtasks: 26-29

import requests
import pandas as pd

TOKEN = "pGVdHcltCcDmIgUwjCIBrOYtAabdjYLR"

stations = {
    "ATL": "GHCND:USW00013874", "LAX": "GHCND:USW00023174",
    "ORD": "GHCND:USW00094846", "DFW": "GHCND:USW00003927",
    "DEN": "GHCND:USW00003017", "JFK": "GHCND:USW00094789",
    "SFO": "GHCND:USW00023234", "SEA": "GHCND:USW00024233",
    "LAS": "GHCND:USW00023169", "MCO": "GHCND:USW00012841"
}

headers = {"token": TOKEN}
all_data = []

for airport, station in stations.items():
    params = {
        "datasetid": "GHCND", "stationid": station,
        "startdate": "2022-04-01", "enddate": "2022-09-30",
        "datatypeid": "PRCP,SNOW,AWND", "limit": 1000, "units": "standard"
    }
    r = requests.get("https://www.ncdc.noaa.gov/cdo-web/api/v2/data",
                     headers=headers, params=params)
    if r.status_code == 200:
        data = r.json().get("results", [])
        for row in data:
            row["airport"] = airport
        all_data.extend(data)

df = pd.DataFrame(all_data)
df.to_csv("/home/haji/weather_data.csv", index=False)

# PySpark: Load and pivot weather data
# weather_raw = spark.read.csv('hdfs://localhost:9000/data/aviation/weather/weather_data.csv', header=True, inferSchema=True)
# weather_pivot = weather_raw
#     .withColumn('date', to_date(substring(col('date'), 1, 10)))
#     .groupBy('airport', 'date')
#     .pivot('datatype', ['PRCP', 'SNOW', 'AWND'])
#     .agg(avg('value'))
#     .withColumn('weather_label',
#         when((col('PRCP') > 10) | (col('SNOW') > 0) | (col('AWND') > 15), 'Stormy')
#         .otherwise('Clear')
#     )
# Records: 5123 raw, 1830 after pivot
# Airports: ATL, LAX, ORD, DFW, DEN, JFK, SFO, SEA, LAS, MCO
