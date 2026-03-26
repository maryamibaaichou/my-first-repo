class HMSService:
    @classmethod
    def fetch_schema(cls, db_name: str, target_tables: list) -> str:
        schema = {
            "flights": """Table: flights
Columns: legId TEXT, searchDate TEXT, flightDate TEXT,
startingAirport TEXT (IATA origin code e.g. ATL),
destinationAirport TEXT (IATA destination code),
isBasicEconomy TEXT, isRefundable TEXT, isNonStop TEXT,
baseFare REAL, totalFare REAL (total price in USD),
seatsRemaining INTEGER, totalTravelDistance REAL (miles),
airline_name TEXT (primary airline name - use this for all airline queries),
segmentsEquipmentDescription TEXT,
segmentsCabinCode TEXT""",

            "airports": """Table: airports
Columns: id INTEGER, ident TEXT, type TEXT, name TEXT,
latitude_deg REAL, longitude_deg REAL, elevation_ft REAL,
continent TEXT, iso_country TEXT, iso_region TEXT,
municipality TEXT, scheduled_service TEXT,
iata_code TEXT (JOIN to flights.startingAirport or destinationAirport)""",

            "runways": """Table: runways
Columns: id INTEGER, airport_ref INTEGER, airport_ident TEXT,
length_ft REAL, width_ft REAL, surface TEXT,
lighted INTEGER, closed INTEGER"""
        }

        if not target_tables:
            return "\n\n".join(schema.values())

        result = []
        for table in target_tables:
            if table in schema:
                result.append(schema[table])
            else:
                result.append(f"Table: {table} (schema not available)")

        return "\n\n".join(result)
