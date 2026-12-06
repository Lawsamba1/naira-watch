"""Transform: raw JSON -> clean parquet (pandas, no Spark)"""
import os
import sys
import glob
import json
import logging
import pandas as pd
from pendulum import datetime
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import RAW_DIR, CLEAN_DIR, CURRENCIES

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def main():
    os.makedirs(CLEAN_DIR, exist_ok=True)
    raw_files = glob.glob(os.path.join(RAW_DIR, "*.json"))
    if not raw_files:
        logger.error("No raw files found. Run extract.py first.")
        sys.exit(1)

    all_rows = []
    for file in raw_files:
        with open(file) as f:
            data = json.load(f)

        base = data.get("base_code", "USD")
       # open.er-api uses "date" = "2026-12-06", use that first.
       # time_last_update_utc is "Sun, 06 Dec 2026..." - [:10] gives garbage.
        raw_date = data.get("date", "") or data.get("time_last_update_utc", "")
        try:
            rate_date = datetime.strptime(raw_date, "%a, %d %b %Y %H:%M:%S %z").strftime("%Y-%m-%d")
        except Exception:
            rate_date = raw_date[:10]
        fetched_at = data.get("time_last_update_utc", "")
        rates = data.get("rates", {})       

    for currency, rate in rates.items():
            if currency not in CURRENCIES:
                continue
            all_rows.append({
                "base_currency": base,
                "rate_date": rate_date,
                "currency": currency,
                "rate": float(rate),
                "fetched_at": fetched_at,
                "transformed_at": pd.Timestamp.now(),
                "source": "open.er-api.com",
            })

    df = pd.DataFrame(all_rows)
    # Drop bad rows
    df = df.dropna(subset=["rate", "rate_date"])
    df = df[df["rate"] > 0]

    out_file = os.path.join(CLEAN_DIR, "fx_rates.parquet")
    df.to_parquet(out_file, index=False)
    logger.info(f"Transform complete: {len(df)} clean rows -> {out_file}")
    logger.info(f"Currencies: {sorted(df['currency'].unique())}")

if __name__ == "__main__":
    main()