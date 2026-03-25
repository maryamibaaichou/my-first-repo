# E2-H1: Severe Weather - Identify weather dates and label flight records
# Subtasks: 26-29
# - Extract price, flight segments, seat data per hub per date
# - Source NOAA weather data (precipitation, wind, snowfall)
# - Join flight data with NOAA records on airport + date
# - Label every record as Stormy or Clear
# Stormy = PRCP > 10 OR SNOW > 0 OR AWND > 15

# NOAA Token: pGVdHcltCcDmIgUwjCIBrOYtAabdjYLR
# Airports covered: ATL, LAX, ORD, DFW, DEN, JFK, SFO, SEA, LAS, MCO
# Date range: 2022-04-01 to 2022-09-30
# Records downloaded: 5123
# After pivot: 1830 airport-date records
