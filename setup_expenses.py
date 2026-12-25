import sqlite3

conn = sqlite3.connect("retail_shop.db")
cursor = conn.cursor()

# 1. Expenses table (rent, bijli, salary, etc.)
cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expense_date TEXT,
    category TEXT,
    description TEXT,
    amount REAL
)
""")

# Sample expenses (sirf pehli baar add honge agar table khali ho)
cursor.execute("SELECT COUNT(*) FROM expenses")
if cursor.fetchone()[0] == 0:
    sample_expenses = [
        ("01-01-2025", "Rent", "Shop Monthly Rent", 15000),
        ("05-01-2025", "Electricity", "Bijli Bill", 3200),
        ("10-01-2025", "Salary", "Helper Salary", 12000),
        ("15-01-2025", "Stock/Purchase", "Grocery Restock", 25000),
    ]
    cursor.executemany(
        "INSERT INTO expenses (expense_date, category, description, amount) VALUES (?, ?, ?, ?)",
        sample_expenses
    )

conn.commit()
conn.close()
print("✅ Expenses table ready!")