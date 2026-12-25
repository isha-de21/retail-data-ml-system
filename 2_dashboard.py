import streamlit as st
import sqlite3
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.linear_model import LinearRegression
from datetime import datetime
from fpdf import FPDF

st.set_page_config(page_title="Retail Shop Dashboard", layout="wide")
st.title("🛒 Mera Retail Shop Dashboard (Live SQL + ML + Profit)")

DB_FILE = "retail_shop.db"

def load_data():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()
    df["visit_date"] = pd.to_datetime(df["visit_date"], format="%d-%m-%Y", errors="coerce")
    return df

def add_sale_to_db(customer_name, city, category, quantity, total_amount, payment_method, store_type, visit_date_str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(bill_id) FROM sales")
    max_id = cursor.fetchone()[0]
    new_bill_id = (max_id or 1000) + 1

    cursor.execute("""
        INSERT INTO sales (bill_id, customer_name, city, product_category, quantity, total_amount, payment_method, store_type, visit_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (new_bill_id, customer_name, city, category, quantity, total_amount, payment_method, store_type, visit_date_str))
    conn.commit()
    conn.close()
    return new_bill_id

def create_pdf_invoice(bill_no, customer_name, city, category, qty, amount, payment, date_str):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "RETAIL SHOP INVOICE", ln=True, align="C")
    pdf.set_font("Arial", "", 12)
    pdf.ln(5)
    pdf.cell(0, 8, f"Bill No: #{bill_no}", ln=True)
    pdf.cell(0, 8, f"Date: {date_str}", ln=True)
    pdf.cell(0, 8, f"Customer: {customer_name} ({city})", ln=True)
    pdf.ln(5)
    pdf.cell(0, 8, f"Category: {category}  |  Qty: {qty}", ln=True)
    pdf.cell(0, 8, f"Payment Method: {payment}", ln=True)
    pdf.ln(5)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, f"Total Amount: Rs. {amount}", ln=True)
    return pdf.output(dest="S").encode("latin-1")

# Data load karo
raw_df = load_data()

# ==========================================
# FEATURE: Add New Sale Form + PDF Invoice
# ==========================================
with st.expander("➕ Add New Sale (Naya Bill Enter Karo)", expanded=False):
    with st.form("new_sale_form", clear_on_submit=True):
        f_col1, f_col2, f_col3, f_col4 = st.columns(4)
        with f_col1:
            new_customer = st.text_input("Customer Name", placeholder="e.g., Rahul Sharma")
            new_city = st.text_input("City", value="Patna")
        with f_col2:
            new_category = st.selectbox("Product Category", sorted(raw_df["product_category"].dropna().unique()))
            new_store = st.selectbox("Store Type", sorted(raw_df["store_type"].dropna().unique()))
        with f_col3:
            new_qty = st.number_input("Quantity", min_value=1, value=1, step=1)
            new_amount = st.number_input("Total Amount (₹)", min_value=1, value=500, step=10)
        with f_col4:
            new_payment = st.selectbox("Payment Method", sorted(raw_df["payment_method"].dropna().unique()))
            new_date = st.date_input("Visit Date", value=datetime.today())

        submitted = st.form_submit_button("💾 Save Bill to Database")
        if submitted:
            if not new_customer.strip():
                st.error("Customer Name zaroori hai!")
            else:
                date_str = new_date.strftime("%d-%m-%Y")
                bill_no = add_sale_to_db(
                    new_customer.strip(), new_city.strip(), new_category,
                    int(new_qty), int(new_amount), new_payment, new_store, date_str
                )
                st.session_state["last_pdf"] = create_pdf_invoice(
                    bill_no, new_customer.strip(), new_city.strip(),
                    new_category, int(new_qty), int(new_amount), new_payment, date_str
                )
                st.session_state["last_bill_no"] = bill_no
                st.success(f"✅ Bill #{bill_no} successfully SQL database mein save ho gaya!")
                st.rerun()

# Form ke BAHAR PDF download button dikhao (taaki rerun ke baad bhi visible rahe)
if "last_pdf" in st.session_state:
    st.download_button(
        label=f"🧾 Download Bill #{st.session_state['last_bill_no']} PDF",
        data=st.session_state["last_pdf"],
        file_name=f"invoice_{st.session_state['last_bill_no']}.pdf",
        mime="application/pdf"
    )


# ==========================================
# FEATURE 4: Admin Login vs Public View
# ==========================================
st.sidebar.header("🔐 Account Mode")
role = st.sidebar.radio("View as:", ["Public / Staff View", "Admin (Owner)"])
is_admin = False

if role == "Admin (Owner)":
    admin_pwd = st.sidebar.text_input("Admin Password", type="password")
    if admin_pwd == "admin123":
        is_admin = True
        st.sidebar.success("✅ Admin Mode Unlocked")
    elif admin_pwd:
        st.sidebar.error("❌ Galat password!")

st.sidebar.divider()


# ==========================================
# FEATURE: Interactive Sidebar Filters
# ==========================================
st.sidebar.header("🔍 Filter Data")

all_cities = sorted(raw_df["city"].dropna().unique())
selected_cities = st.sidebar.multiselect("City", options=all_cities, default=[])

all_categories = sorted(raw_df["product_category"].dropna().unique())
selected_categories = st.sidebar.multiselect("Product Category", options=all_categories, default=[])

all_payments = sorted(raw_df["payment_method"].dropna().unique())
selected_payments = st.sidebar.multiselect("Payment Method", options=all_payments, default=[])

# Apply filters
df = raw_df.copy()
if selected_cities:
    df = df[df["city"].isin(selected_cities)]
if selected_categories:
    df = df[df["product_category"].isin(selected_categories)]
if selected_payments:
    df = df[df["payment_method"].isin(selected_payments)]

st.sidebar.caption(f"Showing **{len(df)}** of **{len(raw_df)}** total bills")

if df.empty:
    st.warning("Is filter ke liye koi data nahi mila. Sidebar se filter clear karo.")
    st.stop()

# ==========================================
# KPIs & Sales Charts
# ==========================================
col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue (Kamai)", f"₹{df['total_amount'].sum():,.0f}")
col2.metric("Total Bills (Orders)", len(df))
col3.metric("Average Bill Value", f"₹{df['total_amount'].mean():,.0f}")

st.divider()

left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Category-wise Sales")
    cat_sales = df.groupby("product_category", as_index=False)["total_amount"].sum()
    fig1 = px.bar(cat_sales, x="product_category", y="total_amount", color="product_category", text_auto=True)
    st.plotly_chart(fig1, use_container_width=True)

with right_col:
    st.subheader("Payment Methods (UPI vs Cash)")
    pay_counts = df["payment_method"].value_counts().reset_index()
    pay_counts.columns = ["payment_method", "count"]
    fig2 = px.pie(pay_counts, names="payment_method", values="count", hole=0.4)
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ==========================================
# ML Demand Forecasting Section
# ==========================================
st.subheader("📈 ML Sales Forecast (Agle 7 Din)")
daily_sales = df.groupby("visit_date", as_index=False)["total_amount"].sum().sort_values("visit_date").reset_index(drop=True)

if len(daily_sales) < 2:
    st.info("Forecast banane ke liye kam se kam 2 alag dates ka data chahiye. Filter thoda broad karo.")
    forecast_df = pd.DataFrame(columns=["Date", "Predicted Sales (₹)"])
else:
    daily_sales["day_number"] = np.arange(len(daily_sales))
    model = LinearRegression()
    model.fit(daily_sales[["day_number"]], daily_sales["total_amount"])

    last_day = daily_sales["day_number"].max()
    future_days = np.arange(last_day + 1, last_day + 8).reshape(-1, 1)
    preds = model.predict(future_days)

    last_date = daily_sales["visit_date"].max()
    future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=7)
    forecast_df = pd.DataFrame({
        "Date": future_dates.strftime("%d-%m-%Y"),
        "Predicted Sales (₹)": [round(max(0, p), 0) for p in preds]
    })

    f_col1, f_col2 = st.columns([2, 1])
    with f_col1:
        fig3 = px.line(forecast_df, x="Date", y="Predicted Sales (₹)", markers=True, title="Next 7 Days Sales Prediction")
        st.plotly_chart(fig3, use_container_width=True)
    with f_col2:
        st.dataframe(forecast_df, use_container_width=True, hide_index=True)

st.divider()

# ==========================================
# Customer Churn Analysis Section
# ==========================================
st.subheader("👥 Customer Status (Active vs At Risk)")
latest_date = df["visit_date"].max()
cust_df = df.groupby("customer_name").agg(
    last_visit=("visit_date", "max"),
    orders=("visit_date", "count"),
    total_spent=("total_amount", "sum")
).reset_index()

cust_df["days_since_visit"] = (latest_date - cust_df["last_visit"]).dt.days
cust_df["status"] = cust_df["days_since_visit"].apply(lambda x: "At Risk (Churn)" if x > 10 else "Active")

c_col1, c_col2 = st.columns([1, 2])
with c_col1:
    status_counts = cust_df["status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]
    fig4 = px.pie(status_counts, names="status", values="count", color="status",
                  color_discrete_map={"Active": "green", "At Risk (Churn)": "red"})
    st.plotly_chart(fig4, use_container_width=True)
with c_col2:
    st.dataframe(cust_df.sort_values("total_spent", ascending=False), use_container_width=True, hide_index=True)

st.divider()

# ==========================================
# Inventory & Low-Stock Alerts Section
# ==========================================
st.subheader("📦 Inventory & Low-Stock Alerts")
try:
    conn = sqlite3.connect(DB_FILE)
    inv_df = pd.read_sql_query("SELECT * FROM inventory", conn)
    conn.close()

    low_stock = inv_df[inv_df["stock_left"] < inv_df["reorder_level"]]
    if not low_stock.empty:
        for _, row in low_stock.iterrows():
            st.error(f"🚨 Low Stock Alert: **{row['product_category']}** mein sirf **{row['stock_left']}** units bache hain! (Min limit: {row['reorder_level']})")
    else:
        st.success("✅ Saari categories mein stock sufficient hai.")

    st.dataframe(inv_df, use_container_width=True, hide_index=True)
except Exception:
    st.warning("Inventory table nahi mila. Pehle `python setup_inventory.py` run karo.")

st.divider()

# ==========================================
# Profit & Expense Tracker Section
# ==========================================
st.subheader("💰 Profit & Expense Tracker")
try:
    conn = sqlite3.connect(DB_FILE)
    exp_df = pd.read_sql_query("SELECT * FROM expenses", conn)
    conn.close()

    total_revenue = df["total_amount"].sum()
    total_expenses = exp_df["amount"].sum()
    net_profit = total_revenue - total_expenses
    profit_margin = (net_profit / total_revenue * 100) if total_revenue > 0 else 0

    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
    p2.metric("Total Expenses", f"₹{total_expenses:,.0f}")
    p3.metric("Net Profit", f"₹{net_profit:,.0f}")
    p4.metric("Profit Margin", f"{profit_margin:.1f}%")

    st.dataframe(exp_df, use_container_width=True, hide_index=True)
except Exception:
    st.warning("Expenses table nahi mila. Pehle `python setup_expenses.py` run karo.")

st.divider()

# ==========================================
# Download Reports Section
# ==========================================
st.subheader("📥 Download Reports (Excel mein kholne ke liye)")
d_col1, d_col2 = st.columns(2)

with d_col1:
    csv_forecast = forecast_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📊 Download 7-Day ML Forecast (CSV)",
        data=csv_forecast,
        file_name="sales_forecast_7days.csv",
        mime="text/csv"
    )

with d_col2:
    csv_churn = cust_df.sort_values("total_spent", ascending=False).to_csv(index=False).encode("utf-8")
    st.download_button(
        label="👥 Download Customer Churn Report (CSV)",
        data=csv_churn,
        file_name="customer_churn_report.csv",
        mime="text/csv"
    )