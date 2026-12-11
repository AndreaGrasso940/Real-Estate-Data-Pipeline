# Real Estate Investment: Data Pipeline & Analysis

An end-to-end data engineering project that evaluates **real estate investments in Sicily**, comparing short-term (Airbnb) and traditional long-term rental returns.

**[Live demo](https://real-estate-data-pipeline-7pepsa2ytc4s2jnbekqxke.streamlit.app/)**

## Objectives

- Build a clean, analysis-ready dataset from four heterogeneous sources through a documented ETL pipeline.
- Compare **Airbnb vs. traditional rent** profitability (yearly ROI) by city and property type.
- Let an investment team run a **what-if simulation** on equity, loan amount and interest rate, and see which properties remain sustainable.
- Expose the data through a **SQL console** and a set of strategic business queries.

## The Pipeline

Built with **Tableau Prep**, following the four phases of the data lifecycle (Extraction, Cleansing, Transformation, Loading).

```mermaid
flowchart TD
    A[Extraction<br/>4 source datasets] --> B[Cleansing<br/>profiling, type fixes, toponym reconciliation]
    B --> C[Join 1<br/>HouseInfo + AirBnBPrice<br/>key: ID]
    C --> D[Aggregation<br/>group by HOUSE_TYPE, City]
    D --> E[Join 2<br/>+ CityInSicily_BUY_RENT<br/>key: City]
    E --> F[Join 3<br/>+ Occupancy Rate<br/>key: City]
    F --> G[Feature engineering<br/>HOUSE_PRICE, AIRBNB_YROI, RENT_YROI, ...]
    G --> H[Loading<br/>Output finale prep.xlsx]
```

**Sources:** `HouseInfo` (structure), `AirBnBPrice` (nightly price), `CityInSicily_BUY_RENT` (€/m² for sale and rent), `Occupancy rate` (by city).

**Data model:** star schema with `HOUSE_INFO` as the fact table and three dimensions (Airbnb price, buy/rent market data, occupancy).

**Output fields:** `AIRBNB_YROI`, `RENT_YROI`, `ANNUAL_AIRBNB_RENT`, `AIRBNB_SERVICE_COST`, `LOCAL_ANNUAL_TAXES`, `HOUSE_PRICE`, `HOUSE_SIZE`, `HOUSE_TYPE`, `City`, `PRICE_PER_NIGHT`, `Occupancy Rate`, among others.

The full methodology (conceptual model, star schema, attribute trees, ETL steps) is documented in the [ETL report](https://github.com/AndreaGrasso940/AndreaGrasso940.github.io/blob/main/etl_report.pdf) in my portfolio.

## The App

| Tab | What it does |
|---|---|
| **SQL Playground & Business Insights** | Three strategic queries (margin analysis, Airbnb vs. rent ROI, low-cost/high-occupancy "sweet spot") plus a live SQL console on an in-memory SQLite database. |
| **Interactive Dashboard** | What-if simulator: set equity, loan and interest rate; the app filters affordable coastal properties and ranks the top 10 by net annual profit (revenue minus loan payment, taxes and service costs). |

## Tech Stack

Python · Pandas · SQLite · Plotly · Streamlit · Tableau Prep

## Run Locally

```bash
git clone https://github.com/AndreaGrasso940/Real-Estate-Data-Pipeline.git
cd Real-Estate-Data-Pipeline
pip install -r requirements.txt
streamlit run app.py
```

## Repository Structure

```
├── app.py                          # Streamlit app (SQL console + dashboard)
├── Output finale prep step 4.xlsx  # Final dataset produced by the ETL
├── requirements.txt
└── LICENSE                         # MIT
```

## Author

Andrea Claudio Grasso
