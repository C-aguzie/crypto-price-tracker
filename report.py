import sqlite3
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from datetime import datetime, timedelta
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
import os

DB_FILE = "prices.db"
SENDER_EMAIL = os.getenv("ALERT_EMAIL")
SENDER_PASS = os.getenv("ALERT_EMAIL_PASS")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL", SENDER_EMAIL)


def export_weekly_report():
    # grab the last 7 days of data
    week_ago = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        "SELECT coin, price_usd, change_24h, recorded_at FROM crypto_prices WHERE recorded_at >= ? ORDER BY recorded_at",
        (week_ago,)
    )
    rows = c.fetchall()
    conn.close()

    if not rows:
        print("No data to export this week.")
        return

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Weekly Prices"

    # header row
    headers = ["Coin", "Price (USD)", "24h Change (%)", "Recorded At"]
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(color="FFFFFF", bold=True)

    for col, h in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    # data rows
    for row_idx, (coin, price, change, recorded_at) in enumerate(rows, start=2):
        ws.cell(row=row_idx, column=1, value=coin.capitalize())
        ws.cell(row=row_idx, column=2, value=round(price, 2))

        change_cell = ws.cell(row=row_idx, column=3, value=round(change, 2))
        # red if drop > 5%, green if gain > 5%
        if change <= -5:
            change_cell.font = Font(color="C00000", bold=True)
        elif change >= 5:
            change_cell.font = Font(color="375623", bold=True)

        ws.cell(row=row_idx, column=4, value=recorded_at)

    # column widths
    col_widths = [14, 16, 18, 22]
    for i, width in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width

    filename = f"crypto_report_{datetime.utcnow().strftime('%Y-%m-%d')}.xlsx"
    wb.save(filename)
    print(f"  Weekly report saved: {filename}")

    _email_report(filename)


def _email_report(filepath):
    if not SENDER_EMAIL or not SENDER_PASS:
        print("  Email creds not set, report saved locally only.")
        return

    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL
    msg["Subject"] = f"Weekly Crypto Report — {datetime.utcnow().strftime('%b %d, %Y')}"
    msg.attach(MIMEText("Weekly price history attached. Generated automatically.", "plain"))

    with open(filepath, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(filepath)}")
        msg.attach(part)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASS)
            server.send_message(msg)
        print(f"  Weekly report emailed to {RECIPIENT_EMAIL}")
    except Exception as e:
        print(f"  Couldn't email report: {e}")
