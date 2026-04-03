import os

def send_slack_alert(anomalies, symbol: str):
    if not anomalies:
        print("No new anomalies to alert.")
        return

    # In a real scenario, this would use the `requests` library to POST to a Slack webhook.
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    
    # Mocking the payload formulation and delivery
    print("\n--- MOCK SLACK ALERT ---")
    print(f"Alerting payload for {len(anomalies)} anomalies in {symbol}:")
    for a in anomalies:
        msg = f"*[{symbol}] Anomaly Detected!*\n"
        msg += f"Time: {a['timestamp']}\n"
        msg += f"Price: ${a['close_price']:.2f}\n"
        msg += f"Change: {a['pct_change']*100:.2f}%\n"
        print(msg)
    print("------------------------\n")
    
    if webhook_url:
        print(f"(Simulated) Sent to {webhook_url}")
    else:
        print("No SLACK_WEBHOOK_URL provided. Simulated alert completed.")
