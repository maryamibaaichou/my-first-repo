# Flight Ticket Meta Search and Analysis System

A production-grade Big Data analytics and AI-powered conversational search platform built on 15 million Expedia flight records.

---

## Team

| Member | Role | Responsibilities |
|--------|------|-----------------|
| Hajar | Backend & Data Engineering | Epic 1 (Sections III-IV), Epic 2 (Sections I, III, IV), Epic 3 (Backend) |
| Maryam | Frontend & Data Analysis | Epic 1 (Sections I-II, V), Epic 2 (Sections II, V), Epic 3 (Frontend) |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Storage | Hadoop HDFS 3.3.6 |
| Warehouse | Apache Hive 4.0.1 |
| Processing | PySpark 3.3.2 |
| Notebooks | Apache Zeppelin 0.11.2 |
| Backend | FastAPI + SQLite + Claude LLM |
| Frontend | Vanilla JS + Leaflet + Chart.js (SkyQuery) |
| Version Control | Git + GitHub |
| Project Management | JIRA (Agile/Scrum) |

---

## Repository Structure
```
Flight-Ticket-Meta-Search-and-Analysis/
├── hajar/                                   # Hajar — Backend & Data Engineering
│   ├── setup/
│   │   ├── hdfs_upload.sh
│   │   ├── hive_tables.sql
│   │   └── start_all.sh
│   ├── epic1/
│   │   ├── E1_H1_aircraft_analysis.py
│   │   ├── E1_H2_runway_analysis.py
│   │   ├── E1_H3_body_type_analysis.py
│   │   ├── E1_H4_splicing_engine.py
│   │   ├── E1_H4_results.txt
│   │   └── E1_H5_cross_alliance.py
│   ├── epic2/
│   │   ├── E2_H1_weather_labeling.py
│   │   ├── E2_H2_weather_dashboard.py
│   │   ├── E2_H3_brand_quality_join.py
│   │   ├── E2_H4_brand_visualization.py
│   │   ├── E2_H5_rail_competition.py
│   │   └── E2_H6_rail_city_pairs.py
│   ├── epic3/flight_backend/
│   │   ├── backend/app/
│   │   │   ├── api/routes.py
│   │   │   ├── core/config.py
│   │   │   ├── schemas/query.py
│   │   │   ├── services/hms_service.py
│   │   │   ├── services/llm_service.py
│   │   │   ├── services/hive_execution_service.py
│   │   │   └── main.py
│   │   ├── backend/runApp.py
│   │   └── frontend/app.py
│   ├── Hajar_Aviation_Analysis.ipynb
│   └── hive_schema.sql
│
└── maryam/                                  # Maryam — Frontend & Data Analysis
    ├── epic-1-data-analysis/
    │   ├── section-1-pricing-airlines/
    │   │   ├── task-baseline-pricing/src/
    │   │   │   └── E1_M1_Pricing_Airlines.zpln
    │   │   ├── task-top-airlines/src/
    │   │   │   └── E1_M2_Airlines_Economy.zpln
    │   │   ├── task-weekday-trends/src/
    │   │   │   └── E1_M3_DayOfWeek_BookingWindow.zpln
    │   │   └── task-weekend-vs-midweek/src/
    │   │       └── E1_M4_Weekend_HiddenFees.zpln
    │   ├── section-2-network-analysis/
    │   │   ├── task-airport-distribution/src/
    │   │   │   └── E1_M5_Network_Analysis.zpln
    │   │   ├── task-hub-pricing/src/
    │   │   │   └── E1_M6_Expensive_Destinations_Hub_Analysis.zpln
    │   │   └── task-nonstop-premium/src/
    │   │       └── E1_M7_NonStop_Premium_Regional_Heatmap.zpln
    │   └── section-5-visual-scenarios/
    │       ├── task-budget-explorer/src/
    │       │   └── E1_M8_Budget_Explorer.zpln           (HARD)
    │       └── task-buy-or-wait/src/
    │           └── E1_M9_BuyOrWait_BookingHeatmap.zpln  (HARD)
    ├── epic-2-data-enrichment/
    │   ├── section-2-wealth-discrimination/
    │   │   └── task-income-pricing-analysis/src/
    │   │       └── E2_M1_M2_Wealth_Geographical_Discrimination.zpln  (HARD)
    │   └── section-5-ghost-fare-monitoring/
    │       └── task-ghost-fare-analysis/src/
    │           └── E2_M3_M4_Ghost_Fare_Monitoring.zpln               (HARD)
    └── epic-3-text-to-sql/
        ├── frontend/
        │   ├── index.html
        │   ├── styles/main.css
        │   └── scripts/
        │       ├── api.js           (E3-M1: backend comms)
        │       ├── chat.js          (E3-M1: loader, messages, stats)
        │       ├── sql-renderer.js  (E3-M2: syntax highlight, copy, collapse)
        │       ├── table-renderer.js(E3-M3: paginated results table)
        │       ├── map-renderer.js  (E3-M4: Leaflet route map)
        │       └── chart-renderer.js(Bonus: auto chart generation)
        ├── section-1-frontend-architecture/task-chat-ui/README.md
        └── section-3-ui-ux/
            ├── task-sql-display/README.md
            ├── task-results-table/README.md
            └── task-route-map/README.md
```

---

## Key Findings

| Analysis | Finding |
|----------|---------|
| Flight Splicing Engine | 950 savings opportunities. Top saving: $1,261 on LGA to CLT to ATL |
| Weather Impact | Stormy days carry +10.4% fare premium, 5.1 fewer days advance booking |
| Brand Markup | JetBlue (satisfaction 83) charges $412 avg — most overpriced vs satisfaction |
| Rail Competition | Rail coverage adds only +1.96% price ceiling effect on short-haul routes |
| Wealth Discrimination | High-income metro departures show higher price-per-mile (Pearson correlation confirmed) |
| Ghost Fare Anomalies | Sawtooth price patterns detected, cross-referenced with Trustpilot complaint data |
| Text-to-SQL | Natural language to HiveQL in 244ms with 3-retry self-correction loop |

---

## Backend API

Base URL: `http://192.168.33.128:8000`

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/text_to_hql` | Convert natural language to HiveQL and execute |
| GET | `/api/v1/health` | Health check |
| GET | `/api/v1/schema` | View injected database schema |

---

## Frontend — SkyQuery Intelligence Terminal

Open `maryam/epic-3-text-to-sql/frontend/index.html` in a browser.
Update `BACKEND_URL` in `scripts/api.js` to your FastAPI server address.

Features: natural language to HiveQL, syntax-highlighted SQL display, paginated results table, interactive Leaflet route map, auto chart generation.

---

## Environment Setup

Start all services: `bash hajar/setup/start_all.sh`
Start backend: `cd hajar/epic3/flight_backend/backend && python3 runApp.py`

---

## Dataset

- Source: Expedia flight search records
- Size: 15,000,000 records — April to September 2022
- Routes: 16 US domestic airports
- External data: NOAA weather, FRED GDP per capita, ACSI satisfaction scores, Trustpilot complaints, Amtrak route maps

---

## Project Management

- Tool: JIRA (Agile/Scrum) — 4 sprints
- Total stories: 31 (14 Hajar + 17 Maryam)
- Hard stories: 11 (6 Hajar + 5 Maryam)
