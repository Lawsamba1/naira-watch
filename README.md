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

FinalCapstoneProject_NairaWatch/
│
├── dags/
│   └── NairaWatch_Pipeline_Dag.py
│
├── data/
│   ├── raw/
│   └── clean/
│
├── docs/
│   ├── presentation.pptx        # Your full PowerPoint
│   ├── slide_7_results.png      # Orange Slide 7
│   └── README.md                # Project documentation
│
├── scripts/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
│
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_weekly_movement.sql
│   ├── 03_best_worst_day.sql
│   ├── 04_moving_average.sql
│   ├── 05_big_moves.sql
│   └── 06_volatility.sql
│
├── .env
├── .gitignore
├── docker-compose.yml
├── requirements.txt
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

## Cleaning Decisions

i. **One row per day:** `rate_date` is UNIQUE. Re-running the pipeline for the same day does an UPSERT, it never creates duplicates.
ii. **Drop nulls:** Any day with a missing/null NGN rate is rejected in `validate.py` and never loaded.
iii. **Reject bad values:** Rates <= 0 are rejected — an exchange rate can never be 0 or negative.
iv. **Type casting:** All rates are cast to `NUMERIC(12,6)` so `1365.57` stays exact, not a float like `1365.569999`.
v. **Derived columns, not raw:** `naira_per_dollar` is taken from the API, `dollar_per_naira` is calculated as `1 / naira_per_dollar`. We never store two conflicting sources for the same value.
vi. **Wide format:** One row per day with `ngn_rate`, `eur_rate`, `gbp_rate` as columns — easier to query for dashboards than one row per currency.
vii. **Audit columns:** Every row keeps `fetched_at`, `transformed_at`, `loaded_at`, and `source` so we can trace any bad row back to its run.

## API Credit

Data source: **ExchangeRate-API — https://open.er-api.com**

Free endpoint used: `https://open.er-api.com/v6/latest/USD`
Base currency: USD. Rates for NGN, EUR, GBP are taken from that one daily response.

## Docker Hub

docker pull lawsamba/nairawatch:latest

## How to Run
a) Pipeline
### 1. Make sure you're in the project folder
cd naira-watch

### 2. Start Docker services
docker compose up -d

### 3. Create the table (only once)
Get-Content sql/schema.sql | docker compose exec -T postgres psql -U postgres -d NairaWatch

### 4. Run the pipeline - one by one
docker compose exec airflow python scripts/extract.py

docker compose exec airflow python scripts/transform.py

docker compose exec airflow python scripts/validate.py

docker compose exec airflow python scripts/load.py

## Check it out
docker compose exec postgres psql -U postgres -d NairaWatch -c "SELECT rate_date, naira_per_dollar FROM naira_rates ORDER BY rate_date DESC LIMIT 3;"

b) Clone the repo:

git clone https://github.com/Lawsamba1/naira-watch.git

cd naira-watch

## How to add and commit to repo

### 1. See what changed
git status

### 2. Add it - for just README:
git add README.md

### Or for everything:
git add .

### 3. Commit it
git commit -m "docs: update README"

### 4. Push to GitHub
git push
