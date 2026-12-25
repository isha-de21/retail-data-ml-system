import sqlite3
import numpy as np
import pandas as pd
from fastapi import FastAPI
from sklearn.linear_model import LinearRegression

app = FastAPI(title="Retail Shop Forecast API")
DB_FILE = "retail_shop.db"

@app.get("/")
def home():
    return {"message": "Retail Shop API chal rahi hai! /forecast par jao."}

@app.get("/forecast")
def get_forecast():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT visit_date, total_amount FROM sales", conn)
    conn.close()

    df["visit_date"] = pd.to_datetime(df["visit_date"], format="%d-%m-%Y", errors="coerce")
    daily_sales = df.groupby("visit_date", as_index=False)["total_amount"].sum().sort_values("visit_date").reset_index(drop=True)

    daily_sales["day_number"] = np.arange(len(daily_sales))
    model = LinearRegression()
    model.fit(daily_sales[["day_number"]], daily_sales["total_amount"])

    last_day = daily_sales["day_number"].max()
    future_days = np.arange(last_day + 1, last_day + 8).reshape(-1, 1)
    preds = model.predict(future_days)

    last_date = daily_sales["visit_date"].max()
    future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=7)

    return {
        "days_predicted": 7,
        "predictions": [
            {"date": d.strftime("%d-%m-%Y"), "predicted_sales": round(max(0.0, float(p)), 2)}
            for d, p in zip(future_dates, preds)
        ]
    }

@app.get("/summary")
def get_summary():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT total_amount FROM sales", conn)
    conn.close()
    return {
        "total_revenue": round(float(df["total_amount"].sum()), 2),
        "total_bills": int(len(df)),
        "average_bill_value": round(float(df["total_amount"].mean()), 2)
    }

@app.get("/churn")
def get_churn_customers():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT customer_name, visit_date, total_amount FROM sales", conn)
    conn.close()
    df["visit_date"] = pd.to_datetime(df["visit_date"], format="%d-%m-%Y", errors="coerce")
    latest_date = df["visit_date"].max()

    cust = df.groupby("customer_name").agg(
        last_visit=("visit_date", "max"),
        total_spent=("total_amount", "sum")
    ).reset_index()
    cust["days_since_visit"] = (latest_date - cust["last_visit"]).dt.days
    at_risk = cust[cust["days_since_visit"] > 10].sort_values("days_since_visit", ascending=False)

    return {
        "at_risk_count": int(len(at_risk)),
        "customers": at_risk[["customer_name", "days_since_visit", "total_spent"]].to_dict(orient="records")
    }