"""Load: clean parquet -> Postgres (pandas + psycopg2, no Spark/Java)"""
import os
import sys
import glob
import logging
import pandas as pd
import psycopg2
from sqlalchemy import create_engine

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import CLEAN_DIR, DB_CONFIG, DB_URL, TABLE_NAME

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def create_table_if_not_exists():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute(f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        id SERIAL PRIMARY KEY,
        base_currency VARCHAR(10) NOT NULL,
        rate_date DATE NOT NULL,
        ngn_rate NUMERIC,
        eur_rate NUMERIC,
        gbp_rate NUMERIC,
        pair VARCHAR(20),
        naira_per_dollar NUMERIC,
        dollar_per_naira NUMERIC,
        fetched_at TIMESTAMP,
        transformed_at TIMESTAMP,
        source VARCHAR(50),
        loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(base_currency, rate_date)
    );
    """)
    conn.commit()
    cur.close()
    conn.close()
    logger.info(f"Table {TABLE_NAME} ready")

def load_file(engine, parquet_file):
    logger.info(f"Loading {parquet_file}")
    df = pd.read_parquet(parquet_file)
    logger.info(f"Read {len(df)} rows")

    # Normalize column names
    df = df.rename(columns={"base": "base_currency", "date": "rate_date"})
    df["rate_date"] = pd.to_datetime(df["rate_date"], errors="coerce", format="mixed", utc=True).dt.date
    df = df.dropna(subset=["rate_date"])
    df["rate"] = pd.to_numeric(df["rate"], errors="coerce")
    df = df.dropna(subset=["rate"])
    if "fetched_at" in df.columns:
       df["fetched_at"] = pd.to_datetime(df["fetched_at"], errors="coerce", format="mixed", utc=True)

    # 1. pandas -> temp table (overwrite)
    temp_table = f"{TABLE_NAME}_temp"
    df.to_sql(temp_table, engine, if_exists="replace", index=False)
    logger.info(f"Wrote {len(df)} rows to temp {temp_table}")

    # 2. UPSERT: Pivot LONG -> WIDE + cross rates, ON CONFLICT DO UPDATE
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute(f"""
    INSERT INTO {TABLE_NAME} (
        base_currency, rate_date, ngn_rate, eur_rate, gbp_rate,
        pair, naira_per_dollar, dollar_per_naira,
        fetched_at, transformed_at, source, loaded_at
    )
    SELECT
        base_currency,
        rate_date,
        MAX(CASE WHEN currency = 'NGN' THEN rate END) AS ngn_rate,
        MAX(CASE WHEN currency = 'NGN' THEN rate END) / NULLIF(MAX(CASE WHEN currency = 'EUR' THEN rate END), 0) AS eur_rate,
        MAX(CASE WHEN currency = 'NGN' THEN rate END) / NULLIF(MAX(CASE WHEN currency = 'GBP' THEN rate END), 0) AS gbp_rate,
        base_currency || '/NGN' AS pair,
        MAX(CASE WHEN currency = 'NGN' THEN rate END) AS naira_per_dollar,
        1.0 / NULLIF(MAX(CASE WHEN currency = 'NGN' THEN rate END), 0) AS dollar_per_naira,
        CAST(MAX(fetched_at) AS TIMESTAMP) AS fetched_at,
        CAST(MAX(transformed_at) AS TIMESTAMP) AS transformed_at,
        MAX(source) AS source,
        CURRENT_TIMESTAMP AS loaded_at
    FROM {temp_table}
    GROUP BY base_currency, rate_date
    ON CONFLICT (base_currency, rate_date) DO UPDATE SET
        ngn_rate = EXCLUDED.ngn_rate,
        eur_rate = EXCLUDED.eur_rate,
        gbp_rate = EXCLUDED.gbp_rate,
        pair = EXCLUDED.pair,
        naira_per_dollar = EXCLUDED.naira_per_dollar,
        dollar_per_naira = EXCLUDED.dollar_per_naira,
        fetched_at = EXCLUDED.fetched_at,
        transformed_at = EXCLUDED.transformed_at,
        source = EXCLUDED.source,
        loaded_at = CURRENT_TIMESTAMP;
    """)
    conn.commit()
    logger.info(f"UPSERT done for {parquet_file}")
    cur.close()
    conn.close()

def main():
    logger.info("LOAD STARTED - pandas version")
    create_table_if_not_exists()
    engine = create_engine(DB_URL)
    files = glob.glob(os.path.join(CLEAN_DIR, "*.parquet"))
    if not files:
        logger.error("No clean files. Run transform.py + validate.py first.")
        sys.exit(1)
    for f in files:
        try:
            load_file(engine, f)
        except Exception as e:
            logger.error(f"Failed to load {f}: {e}")
            sys.exit(1)
    logger.info("OVERALL: LOAD COMPLETE - All data in PostgreSQL")

if __name__ == "__main__":
    main()