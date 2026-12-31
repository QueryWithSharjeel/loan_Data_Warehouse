import os
import pandas as pd
from sqlalchemy import create_engine, text, URL

# PostgreSQL database configuration
DB_CONFIG = {
    "username": "postgres",
    "password": os.getenv("DB_PASSWORD"),
    "host": "localhost",
    "port": 5432,
    "database": "loan_data_warehouse"
}

# Create database connection
def get_engine():
    connection_url = URL.create(
        "postgresql+psycopg2",
        username=DB_CONFIG["username"],
        password=DB_CONFIG["password"],
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        database=DB_CONFIG["database"]
    )
    return create_engine(connection_url)

# Test database connection
def test_connection():
    try:
        engine = get_engine()
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database()")
            )
            return True, result.scalar()
    except Exception as e:
        return False, str(e)

# Fetch data from PostgreSQL
def fetch_data(query):
    engine = get_engine()
    return pd.read_sql(text(query), engine)
