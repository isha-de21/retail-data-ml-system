import sqlite3
import pandas as pd
import smtplib
from email.message import EmailMessage

DB_FILE = "retail_shop.db"

# Apni Gmail details yahan daalo (Test karne ke liye TEST_MODE = True rehne do)
TEST_MODE = True
SENDER_EMAIL = "tumhara_email@gmail.com"
APP_PASSWORD = "xxxx xxxx xxxx xxxx"   # Gmail App Password (16-digit)
RECEIVER_EMAIL = "owner_email@gmail.com"

def build_report():
    conn = sqlite3.connect(DB_FILE)
    sales_df = pd.read_sql_query("SELECT total_amount FROM sales", conn)
    inv_df = pd.read_sql_query("SELECT * FROM inventory", conn)
    conn.close()

    total_rev = sales_df["total_amount"].sum()
    total_bills = len(sales_df)
    low_stock = inv_df[inv_df["stock_left"] < inv_df["reorder_level"]]

    body = f"Retail Shop Daily Summary:\n"
    body += f"- Total Revenue: Rs. {total_rev:,.0f}\n"
    body += f"- Total Bills: {total_bills}\n\n"

    if not low_stock.empty:
        body += "LOW STOCK ALERTS:\n"
        for _, row in low_stock.iterrows():
            body += f"- {row['product_category']}: {row['stock_left']} left (Min: {row['reorder_level']})\n"
    else:
        body += "All inventory categories are sufficiently stocked.\n"

    return body

def send_email(subject, body):
    if TEST_MODE:
        print("=== EMAIL PREVIEW (TEST_MODE=True) ===")
        print(f"To: {RECEIVER_EMAIL}\nSubject: {subject}\n\n{body}")
        return

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECEIVER_EMAIL
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(SENDER_EMAIL, APP_PASSWORD)
        smtp.send_message(msg)
    print("✅ Email alert successfully bhej diya gaya!")

if __name__ == "__main__":
    report = build_report()
    send_email("🛒 Daily Retail Shop Report & Stock Alerts", report)