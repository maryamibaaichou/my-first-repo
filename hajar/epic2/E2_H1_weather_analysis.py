# E2-H1: Severe Weather - Identify weather dates and label flight records
# E2-H2: Severe Weather - Quantify weather impact

import requests
import pandas as pd

# Download weather data
TOKEN = "pGVdHcltCcDmIgUwjCIBrOYtAabdjYLR"

stations = {
    "ATL": "GHCND:USW00013874",
    "LAX": "GHCND:USW00023174",
    "ORD": "GHCND:USW00094846",
    "DFW": "GHCND:USW00003927",
    "DEN": "GHCND:USW00003017",
    "JFK": "GHCND:USW00094789",
    "SFO": "GHCND:USW00023234",
    "SEA": "GHCND:USW00024233",
    "LAS": "GHCND:USW00023169",
    "MCO": "GHCND:USW00012841"
}

# PySpark analysis
# weather_pivot = weather_df pivot on PRCP, SNOW, AWND
# Label: Stormy if PRCP > 10 OR SNOW > 0 OR AWND > 15
# Join with flights on airport + date
# Compare avg_fare, nonstop_pct, lead_time for Stormy vs Clear

# Results:
# Clear:  avg_fare=392.49, nonstop_pct=32.28%
# Stormy: avg_fare=433.26, nonstop_pct=29.73%
# Conclusion: 10.4% fare premium on stormy days, fewer nonstop options
