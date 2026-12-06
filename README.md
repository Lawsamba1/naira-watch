# NairaWatch — USD/NGN Exchange Rate ETL Pipeline

An automated ETL pipeline that fetches daily USD/NGN exchange rates, validates and transforms them, and loads them into PostgreSQL for analysis and dashboarding.

**Example result:** On 2026-12-06, **1 USD = 1,365.57 NGN**.

## Architecture

![Architecture](Nairawatch%20Architecture%20diagram.drawio1.png)

**Flow:** Exchange Rate API → Extract → Transform → Validate → Load → PostgreSQL → Dashboard

## Tech Stack

- **Python** — Extract, Transform, Load scripts
- **Apache Airflow** — Orchestration / Scheduling (DAG)
- **PostgreSQL** — Data Warehouse
- **Docker / Docker Compose** — Containerization
- **Data Source:** open.er-api.com

## Project Structure

naira-watch/
├── dags/
│   └── NairaWatch_Pipeline_Dag.py   # Airflow DAG - runs the pipeline daily
├── sql/
│   ├── schema.sql                   # CREATE TABLE for naira_rates
│   └── analysis.sql                 # Analysis queries (trends, averages, MoM)
├── scripts/
│   ├── extract.py                   # Fetch rates from API
│   ├── transform.py                 # Clean + calculate cross rates
│   ├── validate.py                  # Data quality checks
│   ├── load.py                      # UPSERT into Postgres
│   └── config.py                    # DB / API config
├── data/                            # Raw / staging files (if used)
├── docker-compose.yml               # Airflow + Postgres services
├── Dockerfile
├── requirement.txt
└── README.md


## Database Schema

Table: `naira_rates` — 1 row per day (wide format). See `sql/schema.sql` for the full DDL.

| Column | Description |
| --- | --- |
| rate_date | Date of the rate (UNIQUE) |
| base_currency | Base currency (USD) |
| ngn_rate / naira_per_dollar | NGN per 1 USD |
| eur_rate | NGN per 1 EUR |
| gbp_rate | NGN per 1 GBP |
| pair | e.g. USD/NGN |
| dollar_per_naira | 1 / naira_per_dollar |
| source | open.er-api.com |
| fetched_at / transformed_at / loaded_at | Pipeline timestamps |

## How to Run

1. Clone the repo:
```bash
git clone https://github.com/Lawsamba1/naira-watch.git
cd naira-watch