"""
NairaWatch Pipeline DAG
Runs every day: extract -> transform -> validate -> load
The DAG tells Airflow WHAT to run and in WHAT ORDER.
The real work lives in /scripts.
All scripts are pandas now - no Spark, no Java needed.
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

# --- DAG Settings ---
default_args = {
    "owner": "NairaWatch",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
}

# Paths INSIDE the Docker container
# In docker-compose.yml, you map ./scripts -> /opt/airflow/scripts
# FIXED: was "/opt/airflow/script" (singular) - that folder doesn't exist
SCRIPTS_DIR = "/opt/airflow/scripts"

with DAG(
    dag_id="NairaWatch_Pipeline",
    default_args=default_args,
    description="Daily pipeline: Fetch FX rates -> Transform (pandas) -> Validate -> Load to Postgres (pandas + psycopg2)",
    schedule="@daily",  # Runs once a day, change to "@hourly" if you want hourly
    start_date=datetime(2026, 11, 30),
    catchup=False,  # Don't backfill old dates
    tags=["NairaWatch", "fx", "etl"],
    
) as dag:

    # 1. EXTRACT - Pull from API -> data/raw/*.json
    extract_task = BashOperator(
        task_id="extract",
        bash_command=f"python {SCRIPTS_DIR}/extract.py",
    )

    # 2. TRANSFORM - Clean raw JSON -> data/processed/*.parquet (pandas)
    transform_task = BashOperator(
        task_id="transform",
        bash_command=f"python {SCRIPTS_DIR}/transform.py",
    )

    # 3. VALIDATE - Check clean data, fail if bad
    # If this fails, load will NOT run - that's the point
    validate_task = BashOperator(
        task_id="validate",
        bash_command=f"python {SCRIPTS_DIR}/validate.py",
    )

    # 4. LOAD - Parquet -> PostgreSQL (naira_rates table)
    # FIXED: Now pandas + psycopg2, NOT PySpark. No Java needed.
    load_task = BashOperator(
        task_id="load",
        bash_command=f"python {SCRIPTS_DIR}/load.py",
    )

    # --- Order ---
    extract_task >> transform_task >> validate_task >> load_task