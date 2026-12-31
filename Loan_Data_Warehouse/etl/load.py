import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

USERNAME = "postgres"
PASSWORD = "os.getenv("DB_PASSWORD")"

warehouse_url = URL.create(
    "postgresql+psycopg2",
    username=USERNAME,
    password=PASSWORD,
    host="localhost",
    port=5432,
    database="loan_data_warehouse"
)

warehouse_engine = create_engine(warehouse_url)


def load_table(df, table_name):
    df.to_sql(
        table_name,
        warehouse_engine,
        if_exists="append",
        index=False,
        chunksize=5000
    )

    print(f"Loaded {len(df)} records into {table_name}")
