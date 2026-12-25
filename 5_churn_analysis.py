import sqlite3
import pandas as pd

# 1. SQL database se data lao
conn = sqlite3.connect("retail_shop.db")
df = pd.read_sql_query("SELECT customer_name, visit_date, total_amount FROM sales", conn)
conn.close()

# 2. Date convert karo
df["visit_date"] = pd.to_datetime(df["visit_date"], format="%d-%m-%Y")
latest_date = df["visit_date"].max()

# 3. Har customer ka profile banao (RFM)
customer_df = df.groupby("customer_name").agg(
    last_visit=("visit_date", "max"),
    frequency=("visit_date", "count"),
    total_spent=("total_amount", "sum")
).reset_index()

# 4. Kitne din pehle aaye the (Recency) aur Churn Risk label lagao
customer_df["days_since_last_visit"] = (latest_date - customer_df["last_visit"]).dt.days
customer_df["status"] = customer_df["days_since_last_visit"].apply(
    lambda x: "At Risk (Churn)" if x > 10 else "Active"
)

print("--- Customer Status Summary ---")
print(customer_df["status"].value_counts())
print("\n--- Top 5 Customers ---")
print(customer_df.sort_values("total_spent", ascending=False).head().to_string(index=False))