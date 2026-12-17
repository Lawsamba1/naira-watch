FROM apache/airflow:2.10.5-python3.11
COPY dags/ /opt/airflow/dags/
USER airflow
COPY requirement.txt /requirement.txt
RUN python -m pip install --no-cache-dir -r /requirement.txt