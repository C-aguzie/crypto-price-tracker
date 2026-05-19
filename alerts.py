import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

# put these in a .env file — don't hardcode them
SENDER_EMAIL = os.getenv("ALERT_EMAIL")
SENDER_PASS = os.getenv("ALERT_EMAIL_PASS")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL", SENDER_EMAIL)


def build_email_body(triggered, all_data):
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    lines = []

    for coin, vals in all_data.items():
        price = vals["usd"]
        change = vals.get("usd_24h_change", 0)
        direction = "▲" if change >= 0 else "▼"
        flag = "  ← ALERT" if any(c[0] == coin for c in triggered) else ""
        lines.append(f"{coin.capitalize():<12} ${price:>10,.2f}   {direction} {abs(change):.2f}%{flag}")

    alert_coins = ", ".join(c[0].capitalize() for c in triggered)
    subject = f"⚠️ Crypto Alert: {alert_coins} moved significantly"

    body = f"""Crypto Price Alert
==================
{chr(10).join(lines)}

Tracked at: {timestamp}

This is an automated alert from my crypto tracker.
"""
    return subject, body


def send_alert(triggered, all_data):
    if not SENDER_EMAIL or not SENDER_PASS:
        print("Email creds not set — skipping alert. Set ALERT_EMAIL and ALERT_EMAIL_PASS env vars.")
        return

    subject, body = build_email_body(triggered, all_data)

    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASS)
            server.send_message(msg)
        print(f"  Alert sent → {RECIPIENT_EMAIL}")
    except Exception as e:
        print(f"  Couldn't send alert: {e}")
