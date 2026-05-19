# Crypto Price Tracker + Alert Bot

Tracks Bitcoin, Ethereum, and Solana prices every 30 minutes using the CoinGecko API. Stores everything in SQLite. Sends an email alert when any coin moves more than 5% in 24 hours. Generates a weekly Excel report on Sundays.

Built this as part of a Python automation portfolio — wanted something that actually does something useful rather than just a tutorial exercise.

---

## What it does

- Pulls live prices from CoinGecko (free, no API key needed)
- Saves every snapshot to a local SQLite database
- Detects 24h moves > 5% in either direction and emails an alert
- Auto-generates a weekly Excel summary and emails it to you
- Runs on a schedule — just leave it running

## Stack

- `requests` — API calls
- `sqlite3` — storing price history (built into Python)
- `smtplib` — sending email alerts
- `openpyxl` — building the Excel reports
- `schedule` — running everything on a timer

## Setup

```bash
git clone https://github.com/yourusername/crypto-tracker.git
cd crypto-tracker
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your Gmail credentials.

> **Gmail note:** You'll need an App Password, not your regular password. Go to Google Account → Security → 2-Step Verification → App Passwords.

Then run it:

```bash
python scheduler.py
```

## Changing the coins

Open `tracker.py` and update the `COINS` list. CoinGecko supports 10,000+ coins — use the exact ID from their [coins list endpoint](https://api.coingecko.com/api/v3/coins/list).

```python
COINS = ["bitcoin", "ethereum", "chainlink"]
```

## Changing the alert threshold

Also in `tracker.py`:

```python
ALERT_THRESHOLD = 5.0  # percent
```

## File structure

```
crypto_tracker/
├── tracker.py        # main logic — fetches, saves, checks alerts
├── alerts.py         # email alert builder + sender
├── report.py         # weekly Excel export
├── scheduler.py      # entry point, runs everything on a timer
├── requirements.txt
└── .env.example
```

## Sample alert email

```
Crypto Price Alert
==================
Bitcoin      $63,400.00   ▼ 6.20%  ← ALERT
Ethereum      $3,100.00   ▲ 1.40%
Solana          $145.00   ▼ 0.80%

Tracked at: 2025-04-26 14:00 UTC
```

## Screenshot
![Terminal output](screenshots/terminal.png)
![Alert email](screenshots/alert_email.png)

## Extensible to any coin on CoinGecko — over 10,000 supported
