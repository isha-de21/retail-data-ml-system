# 🛒 End-to-End Retail Store Data & ML System

A complete small-business analytics and management system built from scratch—progressing from basic spreadsheet analysis to an SQLite database, interactive Streamlit dashboard, Machine Learning sales forecasting, customer churn analysis, FastAPI backend, and automated email alerts.

## 🚀 Features
- **Stage 1 (Spreadsheets):** Data cleaning, formulas, and Pivot Tables (category sales & city/payment splits).
- **Stage 2 (Database & Dashboard):** SQLite (`retail_shop.db`) backend with an interactive Streamlit dashboard featuring dynamic sidebar filters, live bill entry, and PDF invoice generation (`fpdf`).
- **Stage 3 (ML & Automation):**
  - 7-day sales forecasting using Linear Regression (`scikit-learn`).
  - Customer churn/RFM analysis (`Active` vs `At Risk`).
  - Low-stock inventory alerts and Profit & Expense tracking.
  - Admin vs Public/Staff role separation in the dashboard.
  - FastAPI backend exposing `/summary`, `/forecast`, and `/churn` endpoints.
  - Automated pipeline (`6_pipeline.py`) and daily email alert script (`7_email_alert.py`).

## 🛠️ Tech Stack
Python · SQLite · Pandas · Scikit-learn · Streamlit · Plotly · FastAPI · Uvicorn · FPDF

## 📂 Project Structure
- `1_load_to_sql.py` – Loads CSV sales data into SQLite
- `2_dashboard.py` – Interactive Streamlit dashboard (Admin & Public modes, ML forecast, Churn, Profit, PDF Invoices)
- `3_forecast_model.py` – Linear Regression 7-day sales forecast
- `4_api.py` – FastAPI backend (`/summary`, `/forecast`, `/churn`)
- `5_churn_analysis.py` – Customer RFM & churn risk script
- `6_pipeline.py` – Automated end-to-end pipeline orchestrator
- `7_email_alert.py` – Daily summary & low-stock email alert script
- `setup_inventory.py` / `setup_expenses.py` – Database setup for inventory & expenses

## ▶️ How to Run Locally
```bash
pip install -r requirements.txt
python 1_load_to_sql.py
python setup_inventory.py
python setup_expenses.py
streamlit run 2_dashboard.py