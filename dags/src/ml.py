import pandas as pd
from sklearn.ensemble import IsolationForest
from sqlalchemy.orm import sessionmaker
from src.db import engine, FinanceData, FinanceAnomaly

def detect_anomalies(symbol: str = "AAPL", contamination: float = 0.05):
    print(f"Running anomaly detection for {symbol}...")
    Session = sessionmaker(bind=engine)
    session = Session()

    # Fetch recent data (e.g., last 100 records) to train/evaluate
    records = session.query(FinanceData).filter_by(symbol=symbol).order_by(FinanceData.timestamp.desc()).limit(200).all()
    
    if len(records) < 20: # Not enough data
        print("Not enough data to run anomaly detection.")
        session.close()
        return []

    # Convert to dataframe
    df = pd.DataFrame([{
        "id": r.id,
        "timestamp": r.timestamp,
        "close_price": r.close_price
    } for r in records]).sort_values("timestamp")

    # Feature engineering: We will use the percentage change as the feature
    df["pct_change"] = df["close_price"].pct_change()
    df = df.dropna()

    if df.empty:
        session.close()
        return []

    # Train Isolation Forest
    model = IsolationForest(contamination=contamination, random_state=42)
    features = df[["pct_change"]].values
    
    df["anomaly"] = model.fit_predict(features)
    # IsolationForest returns -1 for anomalies and 1 for normal data
    # We can also get anomaly scores (lower is more anomalous)
    df["score"] = model.decision_function(features)

    anomalies = df[df["anomaly"] == -1]
    
    detected = []
    # Save newly detected anomalies to DB
    for _, row in anomalies.iterrows():
        # check if already exists
        exists = session.query(FinanceAnomaly).filter_by(symbol=symbol, timestamp=row["timestamp"]).first()
        if not exists:
            print(f"Anomaly Detected! Time: {row['timestamp']}, Price: {row['close_price']}, Pct Change: {row['pct_change']:.4f}")
            new_anomaly = FinanceAnomaly(
                symbol=symbol,
                timestamp=row["timestamp"],
                close_price=row["close_price"],
                anomaly_score=row["score"]
            )
            session.add(new_anomaly)
            detected.append(row.to_dict())

    session.commit()
    session.close()
    
    print(f"Finished anomaly detection. Found {len(detected)} new anomalies.")
    return detected

if __name__ == "__main__":
    detect_anomalies()
