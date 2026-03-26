-- Aviation Database DDL
-- Generated for Flight Ticket Meta Search and Analysis Project

CREATE DATABASE IF NOT EXISTS aviation;
USE aviation;

CREATE EXTERNAL TABLE IF NOT EXISTS flights (
  legId STRING, searchDate STRING, flightDate STRING,
  startingAirport STRING, destinationAirport STRING,
  fareBasisCode STRING, travelDuration STRING, elapsedDays STRING,
  isBasicEconomy STRING, isRefundable STRING, isNonStop STRING,
  baseFare STRING, totalFare STRING, seatsRemaining STRING,
  totalTravelDistance STRING,
  segmentsDepartureTimeEpochSeconds STRING, segmentsDepartureTimeRaw STRING,
  segmentsArrivalTimeEpochSeconds STRING, segmentsArrivalTimeRaw STRING,
  segmentsArrivalAirportCode STRING, segmentsDepartureAirportCode STRING,
  segmentsAirlineName STRING, segmentsAirlineCode STRING,
  segmentsEquipmentDescription STRING, segmentsDurationInSeconds STRING,
  segmentsDistance STRING, segmentsCabinCode STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/data/aviation/flights/'
TBLPROPERTIES ("skip.header.line.count"="1");

CREATE EXTERNAL TABLE IF NOT EXISTS airports (
  id STRING, ident STRING, type STRING, name STRING,
  latitude_deg STRING, longitude_deg STRING, elevation_ft STRING,
  continent STRING, iso_country STRING, iso_region STRING,
  municipality STRING, scheduled_service STRING,
  gps_code STRING, iata_code STRING, local_code STRING,
  home_link STRING, wikipedia_link STRING, keywords STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/data/aviation/airports/'
TBLPROPERTIES ("skip.header.line.count"="1");

CREATE EXTERNAL TABLE IF NOT EXISTS runways (
  id STRING, airport_ref STRING, airport_ident STRING,
  length_ft STRING, width_ft STRING, surface STRING,
  lighted STRING, closed STRING,
  le_ident STRING, le_latitude_deg STRING, le_longitude_deg STRING,
  le_elevation_ft STRING, le_heading_degt STRING, le_displaced_threshold_ft STRING,
  he_ident STRING, he_latitude_deg STRING, he_longitude_deg STRING,
  he_elevation_ft STRING, he_heading_degt STRING, he_displaced_threshold_ft STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/data/aviation/runways/'
TBLPROPERTIES ("skip.header.line.count"="1");

CREATE EXTERNAL TABLE IF NOT EXISTS countries (
  id STRING, code STRING, name STRING,
  continent STRING, wikipedia_link STRING, keywords STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/data/aviation/countries/'
TBLPROPERTIES ("skip.header.line.count"="1");

CREATE EXTERNAL TABLE IF NOT EXISTS regions (
  id STRING, code STRING, local_code STRING, name STRING,
  continent STRING, iso_country STRING,
  wikipedia_link STRING, keywords STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/data/aviation/regions/'
TBLPROPERTIES ("skip.header.line.count"="1");
