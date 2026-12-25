import pandas as pd
import sqlite3

# 1. Apni CSV file ko read karo
df = pd.read_csv("Indian Retail Store.csv")

# 2. Ek naya SQL database (digital locker) banao jiska naam 'retail_shop.db' hai
conn = sqlite3.connect("retail_shop.db")

# 3. Saara CSV data ek table ('sales') ke andar daal do
df.to_sql("sales", conn, if_exists="replace", index=False)

# 4. Check karo ki data sahi se gaya ya nahi (ek chhota SQL question pooch kar)
query = """
SELECT product_category, SUM(total_amount) AS total_sales
FROM sales
GROUP BY product_category
ORDER BY total_sales DESC
"""
result = pd.read_sql_query(query, conn)
print("--- SQL Database se nikla hua result ---")
print(result)

conn.close()