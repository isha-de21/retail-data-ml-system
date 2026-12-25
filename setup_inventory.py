import sqlite3

conn = sqlite3.connect("retail_shop.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS inventory (
    product_category TEXT PRIMARY KEY,
    stock_left INTEGER,
    reorder_level INTEGER
)
""")

# Sample stock data (apni marzi se change kar sakti ho)
items = [
    ("Grocery", 8, 15),       # Low stock alert!
    ("Electronics", 20, 10),
    ("Clothing", 5, 12),      # Low stock alert!
    ("Stationery", 25, 10)
]
cursor.executemany("INSERT OR REPLACE INTO inventory VALUES (?, ?, ?)", items)
conn.commit()
conn.close()
print("✅ Inventory table ready!")