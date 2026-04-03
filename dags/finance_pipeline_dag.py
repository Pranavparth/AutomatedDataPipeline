from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

# We ensure src is importable
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.db import init_db
from src.ingest import ingest_stock_data
from src.ml import detect_anomalies
from src.alert import send_slack_alert

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Define the DAG
with DAG(
    'finance_anomaly_pipeline',
    default_args=default_args,
    description='A simple finance data ingestion and anomaly detection pipeline',
    schedule_interval=timedelta(hours=1),
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['finance', 'ml'],
) as dag:

    # Task 1: Initialize Database Tables
    task_init_db = PythonOperator(
        task_id='initialize_db',
        python_callable=init_db,
    )

    # Task 2: Ingest Finance Data from yfinance
    # Use SPY or Apple as the asset
    SYMBOL = "AAPL"
    
    task_ingest = PythonOperator(
        task_id='ingest_data',
        python_callable=ingest_stock_data,
        op_kwargs={'symbol': SYMBOL, 'period': '5d', 'interval': '1h'},
    )

    # Task 3: Run Machine Learning Anomaly Detection
    def detect_and_push(**context):
        # We wrap it to push the detected anomalies to XCom for alerting task
        anomalies = detect_anomalies(symbol=SYMBOL, contamination=0.05)
        # Push to XCom to pass it down to the next task
        context['ti'].xcom_push(key='detected_anomalies', value=anomalies)

    task_detect = PythonOperator(
        task_id='detect_anomalies',
        python_callable=detect_and_push,
        provide_context=True,
    )

    # Task 4: Alerting
    def alert_if_needed(**context):
        anomalies = context['ti'].xcom_pull(key='detected_anomalies', task_ids='detect_anomalies')
        send_slack_alert(anomalies=anomalies, symbol=SYMBOL)

    task_alert = PythonOperator(
        task_id='send_alerts',
        python_callable=alert_if_needed,
        provide_context=True,
    )

    # Define dependencies
    task_init_db >> task_ingest >> task_detect >> task_alert
