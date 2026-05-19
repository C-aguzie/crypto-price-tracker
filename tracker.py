from dotenv import load_dotenv
load_dotenv()

import requests
import sqlite3
from datetime import datetime, timezone
from alerts import send_alert
from report import export_weekly_report

# coins to track — swap out "solana" for whatever altcoin you want
COINS = ["bitcoin", "ethereum", "solana","cardano","polkadot","bnb","ripple","dogecoin","avalanche","chainlink","uniswap","litecoin","stellar","vechain","tron","filecoin","tezos","cosmos","algorand","aave","sushi","compound","maker","yearn-finance"]
ALERT_THRESHOLD = 0.1  # percent

DB_FILE = "prices.db"


def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS crypto_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            coin TEXT,
            price_usd REAL,
            change_24h REAL,
            recorded_at TEXT
        )
    """)
    conn.commit()
    conn.close()


def fetch_prices():
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": ",".join(COINS),
        "vs_currencies": "usd",
        "include_24hr_change": "true"
    }

    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException as e:
        print(f"[{datetime.now()}] API call failed: {e}")
        return None


def save_prices(data):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    for coin, vals in data.items():
        c.execute(
            "INSERT INTO crypto_prices (coin, price_usd, change_24h, recorded_at) VALUES (?, ?, ?, ?)",
            (coin, vals["usd"], vals.get("usd_24h_change", 0), now)
        )

    conn.commit()
    conn.close()


def check_alerts(data):
    triggered = []
    for coin, vals in data.items():
        change = vals.get("usd_24h_change", 0)
        if abs(change) >= ALERT_THRESHOLD:
            triggered.append((coin, vals["usd"], change))

    if triggered:
        send_alert(triggered, data)


def run():
    now_utc = datetime.now(timezone.utc)
    print(f"\n[{now_utc.strftime('%H:%M:%S')} UTC] Running tracker...")
    
    data = fetch_prices()
    if not data:
        return

    save_prices(data)
    check_alerts(data)

    # print a quick summary to terminal
    for coin, vals in data.items():
        change = vals.get("usd_24h_change", 0)
        direction = "▲" if change >= 0 else "▼"
        print(f"  {coin.capitalize():<12} ${vals['usd']:>10,.2f}   {direction} {abs(change):.2f}%")

    # Sunday = weekday 6
    if datetime.now(timezone.utc).weekday() == 6:
        export_weekly_report()


if __name__ == "__main__":
    init_db()
    run()
