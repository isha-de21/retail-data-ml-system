import sqlite3
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

# 1. SQL database se data lao
conn = sqlite3.connect("retail_shop.db")
df = pd.read_sql_query("SELECT visit_date, total_amount FROM sales", conn)
conn.close()

# 2. Date ko sahi format mein badlo aur daily total sales nikalo
df["visit_date"] = pd.to_datetime(df["visit_date"], format="%d-%m-%Y")
daily_sales = df.groupby("visit_date", as_index=False)["total_amount"].sum()
daily_sales = daily_sales.sort_values("visit_date").reset_index(drop=True)

# 3. ML model ke liye date ko number (Day 1, Day 2, ...) banao
daily_sales["day_number"] = np.arange(len(daily_sales))

# 4. Linear Regression model train karo
X = daily_sales[["day_number"]]   # Input: din ka number
y = daily_sales["total_amount"]   # Output: us din ki total sale

model = LinearRegression()
model.fit(X, y)

# 5. Agle 7 din ki sales predict karo
last_day = daily_sales["day_number"].max()
future_days = np.arange(last_day + 1, last_day + 8).reshape(-1, 1)
predictions = model.predict(future_days)

print("--- Agle 7 Din Ki Predicted Sales ---")
for i, pred in enumerate(predictions, start=1):
    # Negative value se bachne ke liye max(0, pred)
    print(f"Day +{i}: ₹{max(0, pred):,.0f}")