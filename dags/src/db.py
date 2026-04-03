import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base

# Airflow sets up a postgres DB for us in the docker-compose (hostname: postgres).
# We'll use the same DB for our application data for simplicity.
DB_URI = os.getenv("APP_DB_URI", "postgresql+psycopg2://airflow:airflow@postgres:5432/airflow")

engine = create_engine(DB_URI)
Base = declarative_base()

class FinanceData(Base):
    __tablename__ = 'finance_data'
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(50), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    open_price = Column(Float)
    high_price = Column(Float)
    low_price = Column(Float)
    close_price = Column(Float)
    volume = Column(Float)

class FinanceAnomaly(Base):
    __tablename__ = 'finance_anomalies'
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(50), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    close_price = Column(Float)
    anomaly_score = Column(Float)

def init_db():
    print("Initializing Database tables...")
    Base.metadata.create_all(engine)
    print("Tables created successfully.")

if __name__ == "__main__":
    init_db()
