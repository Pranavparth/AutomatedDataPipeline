import pandas as pd
import yfinance as yf
from sqlalchemy.orm import sessionmaker
from src.db import engine, FinanceData

def ingest_stock_data(symbol: str = "AAPL", period: str = "5d", interval: str = "1h"):
    print(f"Fetching {period} of data for {symbol} at {interval} intervals...")
    stock = yf.Ticker(symbol)
    df = stock.history(period=period, interval=interval)
    
    if df.empty:
        print("No data fetched. Possibly invalid symbol.")
        return 0
    
    # yfinance returns index as DatetimeIndex (with timezone info sometimes)
    df = df.reset_index()
    # Normalize timestamp column name based on what yfinance returns (usually "Datetime" for intraday, "Date" for daily)
    time_col = "Datetime" if "Datetime" in df.columns else "Date"
    
    Session = sessionmaker(bind=engine)
    session = Session()
    
    records_added = 0
    for _, row in df.iterrows():
        # Check if record exists to avoid duplicates
        ts = row[time_col].to_pydatetime()
        # strip timezone for storing in simple postgres timestamp column if needed
        if ts.tzinfo is not None:
             ts = ts.replace(tzinfo=None)
             
        exists = session.query(FinanceData).filter_by(symbol=symbol, timestamp=ts).first()
        if not exists:
            new_record = FinanceData(
                symbol=symbol,
                timestamp=ts,
                open_price=row["Open"],
                high_price=row["High"],
                low_price=row["Low"],
                close_price=row["Close"],
                volume=row["Volume"]
            )
            session.add(new_record)
            records_added += 1
            
    session.commit()
    session.close()
    print(f"Ingested {records_added} new records for {symbol}.")
    return records_added

if __name__ == "__main__":
    ingest_stock_data()
