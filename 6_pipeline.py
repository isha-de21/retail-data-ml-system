import subprocess
import sys

def run_step(script_name):
    print(f"\n>>> Running {script_name}...")
    result = subprocess.run([sys.executable, script_name], capture_output=False)
    if result.returncode != 0:
        print(f"Error in {script_name}! Pipeline stopped.")
        sys.exit(1)

if __name__ == "__main__":
    print("🚀 Starting Automated Retail Data Pipeline...")
    run_step("1_load_to_sql.py")      # Step 1: CSV -> SQL
    run_step("3_forecast_model.py")   # Step 2: Fresh 7-day forecast
    run_step("5_churn_analysis.py")   # Step 3: Repeat/churn customer update
    print("\n✅ Pipeline complete! Dashboard aur API ab latest data dikha rahe hain.")