# Loan Repayment and Analysis using a Data Warehouse

## About
This project analyzes loan distribution and repayment. Data is moved from an operational PostgreSQL database into a data warehouse using Python, then shown in Power BI and Streamlit.

## Tools used
- PostgreSQL
- Python (ETL)
- Power BI
- Streamlit

## Features
- Loan totals by branch, loan type and month
- Repayment and overdue analysis
- Filters, borrower search and CSV download

## Folder structure
- `database/` - SQL files for both databases
- `etl/` - extract, transform and load scripts
- `powerbi/` - dashboard file
- `streamlit_app/` - web app
- `screenshots/` - project screenshots

## How to run
1. Create two PostgreSQL databases (the warehouse is named `loan_data_warehouse`) and run the SQL files from `database/` in them using `psql`.
2. Install packages: `pip install -r streamlit_app/requirements.txt`
3. Set your password (PowerShell): `$env:DB_PASSWORD="your_password"`
4. Start the app: `python -m streamlit run streamlit_app/app.py`

## Author
Sharjeel Iqbal - 2412267
Abdul Haseeb - 2412228
Jai Jagdeesh - 2412245
