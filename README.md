# Automated Financial Data Pipeline with Anomaly Detection

A production-grade ETL pipeline that monitors financial market data from a public API, storing and processing it to detect unusual spikes and crashes, and sending automated mock-Slack alerts. The entire system is built utilizing Python and orchestrated with **Apache Airflow**. Infrastructure runs in **Docker** containers.

## 🚀 Tech Stack
- **Python 3.10**
- **Apache Airflow 2.8.1** (Task Scheduling & Pipeline Orchestration)
- **Docker Compose** (Containerization)
- **Scikit-Learn** (ML - Isolation Forest)
- **YFinance** (Financial Data API)
- **PostgreSQL** (Data Storage)

## 📁 Architecture / Structure
- `dags/finance_pipeline_dag.py`: The Main Airflow Workflow definitions.
- `dags/src/db.py`: Establishes the Postgres tables `finance_data` and `finance_anomalies`.
- `dags/src/ingest.py`: Fetches hourly Apple (AAPL) stock data using `yfinance`.
- `dags/src/ml.py`: Loads rolling history data from DB and runs an `IsolationForest` model to flag price change percentage anomalies.
- `dags/src/alert.py`: Simulated slack webhook formatted alert.
- `docker-compose.yaml`: Configured with Postgres, Redis, and custom Python 3.10 Airflow webserver/sheduler workers.
- `Dockerfile`: Prepares custom constraints.

## 🛠 Setup & Run Instructions

**1. Clone the repository and initialize the database**
```bash
docker compose build
docker compose up airflow-init -d
```

**2. Start up the entire Pipeline Cluster**
```bash
docker compose up -d
```
*(Wait 1-2 minutes for the database and webservers to become healthy)*

**3. Access Airflow Dashboard**
- Open your browser to `http://localhost:8080`
- Login with the default credentials:
  - Username: `airflow`
  - Password: `airflow`

**4. Execute the Pipeline**
- Unpause the `finance_anomaly_pipeline`
- Hit "Trigger DAG" in the top right to start ingesting the market data and calculating anomalies!

## Customization
- To connect a real Slack channel, put your webhook URL inside `.env`:
  `SLACK_WEBHOOK_URL="https://hooks.slack.com/services/.../%22`
- Change the target stock ticker in `dags/finance_pipeline_dag.py` from `AAPL` to `SPY` or `BTC-USD`.
