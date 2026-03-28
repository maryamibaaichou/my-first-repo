# Flight Ticket Meta Search and Analysis System

A production-grade Big Data analytics and AI-powered conversational search platform built on 15 million Expedia flight records.

---

## Project Overview

This system combines a distributed Big Data pipeline with an AI Text-to-SQL conversational interface to analyze aviation pricing behavior, uncover route optimization opportunities, and make flight data queryable in plain English.

---

## Team

| Member | Role | Responsibilities |
|--------|------|-----------------|
| **Hajar** | Backend & Data Engineering | Epic 1 (Sections III-IV), Epic 2 (Sections I, III, IV), Epic 3 (Backend) |
| **Maryam** | Frontend & Data Analysis | Epic 1 (Sections I-II, V), Epic 2 (Sections II, V), Epic 3 (Frontend) |

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Storage | Hadoop HDFS 3.3.6 |
| Warehouse | Apache Hive 4.0.1 |
| Processing | PySpark 3.3.2 |
| Notebooks | Apache Zeppelin 0.11.2 |
| Backend | FastAPI + SQLite + Claude LLM |
| Frontend | React (Maryam) / Streamlit (demo) |
| Version Control | Git + GitHub |
| Project Management | JIRA (Agile/Scrum) |

---

## Repository Structure
```
Flight-Ticket-Meta-Search-and-Analysis/
├── hajar/                          # Hajar — Backend & Data
│   ├── setup/
│   │   ├── hdfs_upload.sh          # HDFS data ingestion script
│   │   ├── hive_tables.sql         # Hive table creation DDL
│   │   └── start_all.sh            # Full environment startup script
│   ├── epic1/
│   │   ├── E1_H1_aircraft_analysis.py      # Aircraft model usage and pricing
│   │   ├── E1_H2_runway_analysis.py        # Runway length vs ticket price
│   │   ├── E1_H3_body_type_analysis.py     # Wide/narrow/regional jet pricing
│   │   ├── E1_H4_splicing_engine.py        # Intelligent flight splicing engine
│   │   ├── E1_H4_results.txt               # Splicing engine output (950 opportunities)
│   │   └── E1_H5_cross_alliance.py         # Cross-alliance Frankenstein routes
│   ├── epic2/
│   │   ├── E2_H1_weather_labeling.py       # NOAA weather data integration
│   │   ├── E2_H2_weather_dashboard.py      # Stormy vs Clear day analysis
│   │   ├── E2_H3_brand_quality_join.py     # Brand markup and satisfaction join
│   │   ├── E2_H4_brand_visualization.py    # Bubble chart visualization
│   │   ├── E2_H5_rail_competition.py       # Rail competition price ceiling
│   │   └── E2_H6_rail_city_pairs.py        # Rail vs flight comparison display
│   ├── epic3/
│   │   └── flight_backend/
│   │       ├── backend/
│   │       │   ├── app/
│   │       │   │   ├── api/routes.py               # REST endpoints
│   │       │   │   ├── core/config.py              # Configuration and API keys
│   │       │   │   ├── schemas/query.py             # Pydantic request/response models
│   │       │   │   ├── services/hms_service.py      # Schema injection service
│   │       │   │   ├── services/llm_service.py      # Claude LLM integration
│   │       │   │   ├── services/hive_execution_service.py  # SQL execution + self-correction
│   │       │   │   └── main.py                     # FastAPI app factory
│   │       │   └── runApp.py                       # Uvicorn startup script
│   │       └── frontend/app.py                     # Streamlit demo UI
│   ├── Hajar_Aviation_Analysis.ipynb   # Zeppelin notebook export
│   └── hive_schema.sql                 # Hive DDL for all tables
└── maryam/                         # Maryam — Frontend & Data
    └── ...
```

---

## Key Findings

| Analysis | Finding |
|----------|---------|
| Flight Splicing Engine | 950 savings opportunities found across 95 dates. Top saving: **$1,261** on LGA to CLT to ATL |
| Weather Impact | Stormy days carry a **+10.4% fare premium** and 5.1 fewer days advance booking |
| Brand Markup | JetBlue (satisfaction 83) charges only $302 — most underpriced. United (satisfaction 71) charges $412 — most overpriced |
| Rail Competition | Rail coverage adds only **+1.96%** price ceiling effect on short-haul routes |
| Runway Length | Major airports (>10k ft) avg **$380** vs medium airports **$335** |
| Text-to-SQL | Natural language to SQL in **244ms** with 3-retry self-correction loop |

---

## Backend API

The FastAPI backend is running at:
```
Base URL: http://192.168.33.128:8000
```

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/text_to_hql` | Convert natural language to SQL and execute |
| GET | `/api/v1/health` | Health check |
| GET | `/api/v1/schema` | View injected database schema |

### Example Request
```bash
curl -X POST http://192.168.33.128:8000/api/v1/text_to_hql \
  -H "Content-Type: application/json" \
  -d '{"db_name":"aviation","target_tables":["flights"],"user_query":"What is the average ticket fare?"}'
```

### Example Response
```json
{
  "status": "success",
  "generated_hql": "SELECT AVG(totalFare) AS average_ticket_fare FROM flights LIMIT 100",
  "data": [{"average_ticket_fare": 349.81}],
  "execution_time_ms": 244.94,
  "correction_attempts": 0
}
```

---

## Environment Setup

### Infrastructure
- Ubuntu 22.04 VM
- Hadoop 3.3.6
- Apache Hive 4.0.1
- Spark 3.3.2
- Zeppelin 0.11.2

### Start All Services (Hajar's VM)
```bash
bash hajar/setup/start_all.sh
```

### Start Backend
```bash
cd hajar/epic3/flight_backend/backend
python3 runApp.py
```

---

## Dataset

- **Source:** Expedia flight search records
- **Size:** 15,000,000 records
- **Period:** April to September 2022
- **Routes:** 16 US domestic airports
- **External data:** NOAA weather, ACSI airline satisfaction, Amtrak route maps

---

## Project Management

- **Tool:** JIRA (Agile/Scrum)
- **Sprints:** 4 sprints
- **Total stories:** 31 (14 Hajar + 17 Maryam)
- **Hard stories:** 11 (6 Hajar + 5 Maryam)
