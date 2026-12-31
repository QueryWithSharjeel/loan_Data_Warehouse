import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

USERNAME = "postgres"
PASSWORD = "os.getenv("DB_PASSWORD")"

source_url = URL.create(
    "postgresql+psycopg2",
    username=USERNAME,
    password=PASSWORD,
    host="localhost",
    port=5432,
    database="loan_operational_db"
)

source_engine = create_engine(source_url)

def extract_table(table_name):
    query = f"SELECT * FROM {table_name}"
    return pd.read_sql(query, source_engine)

def extract_all():
    tables = [
        "borrowers",
        "branches",
        "loan_types",
        "loan_applications",
        "loans",
        "loan_installments",
        "payments"
    ]

    data = {}

    for table in tables:
        data[table] = extract_table(table)
        print(f"Extracted {len(data[table])} records from {table}")

    return data
