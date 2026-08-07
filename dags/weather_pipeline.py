from datetime import datetime
import os
import sys

sys.path.append("/opt/airflow/src")

from airflow import DAG
from airflow.operators.python import PythonOperator

from extract import extract_data
from transform import transform_data
from load import load_data


DEFAULT_CITY = os.getenv("WEATHER_CITY", "Paris")


def extract_task(**context):
    print(f"Extracting weather data for {DEFAULT_CITY}")
    weather_data = extract_data(DEFAULT_CITY)

    context["ti"].xcom_push(
        key="weather_data",
        value=weather_data
    )


def transform_task(**context):
    weather_data = context["ti"].xcom_pull(
        key="weather_data",
        task_ids="extract"
    )

    transformed_data = transform_data(weather_data)

    context["ti"].xcom_push(
        key="transformed_data",
        value=transformed_data
    )


def load_task(**context):
    transformed_data = context["ti"].xcom_pull(
        key="transformed_data",
        task_ids="transform"
    )

    load_data(transformed_data)

with DAG(
    dag_id="weather_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule="@hourly",
    catchup=False,
) as dag:

    extract = PythonOperator(
        task_id="extract",
        python_callable=extract_task
    )

    transform = PythonOperator(
        task_id="transform",
        python_callable=transform_task
    )

    load = PythonOperator(
        task_id="load",
        python_callable=load_task
    )

    extract >> transform >> load
