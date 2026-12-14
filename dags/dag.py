import sys
from datetime import datetime

from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator

sys.path.append("/opt/airflow/project")

from data_processing import main as clean_and_load

with DAG(
    dag_id="simple_harassment_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
) as dag:

    clean_and_load_task = PythonOperator(
        task_id="clean_and_load",
        python_callable=clean_and_load,
    )
