import os

# --- Paths ---
# Works both locally and inside Docker
# Local: ./data, Docker: /opt/airflow/data (mounted)
BASE_DIR = os.getenv("NAIRAWATCH_BASE", "/opt/airflow")
if not os.path.exists(os.path.join(BASE_DIR, "data")):
    BASE_DIR = "."  # fallback when running locally: python scripts/extract.py

DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DIR = os.path.join(DATA_DIR, "raw")
CLEAN_DIR = os.path.join(DATA_DIR, "processed")
# For local runs, also support ./data
if BASE_DIR == ".":
    RAW_DIR = "data/raw"
    CLEAN_DIR = "data/processed"

# --- Database ---
DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", "5434"),
    "dbname": os.getenv("POSTGRES_DB", "NairaWatch"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", "postgres"),
}

DB_URL = (
    f"postgresql+psycopg2://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['dbname']}"
)

TABLE_NAME = "naira_rates"

# --- FX ---
BASE_CURRENCY = "USD"
# 5 currencies you track
CURRENCIES = ["NGN", "USD", "EUR", "GBP", "CNY"]

# Free API - no key needed for this endpoint
API_URL = "https://open.er-api.com/v6/latest/USD"