"""Extract: Fetch FX rates from API -> data/raw/*.json"""
import os
import sys
import json
import logging
from datetime import datetime
import requests

# Allow running as: python scripts/extract.py OR python /opt/airflow/scripts/extract.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import RAW_DIR, API_URL, BASE_CURRENCY

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def main():
    os.makedirs(RAW_DIR, exist_ok=True)
    logger.info(f"Fetching FX rates from {API_URL}")

    resp = requests.get(API_URL, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    if data.get("result") != "success":
        raise ValueError(f"API failed: {data}")

    today = datetime.now().strftime("%Y-%m-%d")
    out_file = os.path.join(RAW_DIR, f"fx_rates_{today}.json")
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)

    logger.info(f"Saved {len(data.get('rates', {}))} rates to {out_file}")
    logger.info("EXTRACT COMPLETE")

if __name__ == "__main__":
    main()