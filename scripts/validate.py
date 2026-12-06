"""Validate: Check clean parquet, fail if bad so load will NOT run"""
import os
import sys
import logging
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import CLEAN_DIR, CURRENCIES

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def main():
    file = os.path.join(CLEAN_DIR, "fx_rates.parquet")
    if not os.path.exists(file):
        logger.error(f"Missing {file}. Run transform.py first.")
        sys.exit(1)

    df = pd.read_parquet(file)
    logger.info(f"Validating {len(df)} rows")

    errors = []
    if df.empty:
        errors.append("DataFrame is empty")
    if df["rate"].isna().any():
        errors.append("Null rates found")
    if (df["rate"] <= 0).any():
        errors.append("Rate <= 0 found")
    if df.duplicated(subset=["base_currency", "rate_date", "currency"]).any():
        errors.append("Duplicate base+date+currency found")
    missing = set(CURRENCIES) - set(df["currency"].unique())
    if missing:
        logger.warning(f"Missing currencies (warning only): {missing}")
    if "NGN" not in df["currency"].values:
        errors.append("NGN missing - NairaWatch must have NGN")

    if errors:
        for e in errors:
            logger.error(f"VALIDATION FAILED: {e}")
        sys.exit(1)

    logger.info("VALIDATION PASSED")

if __name__ == "__main__":
    main()