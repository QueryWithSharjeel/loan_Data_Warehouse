import os
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

USERNAME = "postgres"
PASSWORD = "os.getenv("DB_PASSWORD")"
HOST = "localhost"
PORT = 5432

# Operational database
source_url = URL.create(
    "postgresql+psycopg2",
    username=USERNAME,
    password=PASSWORD,
    host=HOST,
    port=PORT,
    database="loan_operational_db"
)

# Data warehouse
warehouse_url = URL.create(
    "postgresql+psycopg2",
    username=USERNAME,
    password=PASSWORD,
    host=HOST,
    port=PORT,
    database="loan_data_warehouse"
)

try:
    source_engine = create_engine(source_url)
    warehouse_engine = create_engine(warehouse_url)

    with source_engine.connect() as conn:
        print("Operational Database Connected!")
        count = conn.execute(
            text("SELECT COUNT(*) FROM borrowers")
        ).scalar()
        print("Total Borrowers:", count)

    with warehouse_engine.connect() as conn:
        print("Data Warehouse Connected!")

except Exception as e:
    print("Connection Error:", e)