
import pandas as pd
from sqlalchemy import text

from etl.extract import extract_all
from etl.transform import (
    transform_borrowers,
    transform_branches,
    transform_loan_types,
    transform_statuses,
    transform_dates,
    transform_loans,
    transform_repayments
)
from etl.load import load_table, warehouse_engine


def run_etl():

    print("\n========== ETL STARTED ==========\n")

    # 1. Extract operational data
    data = extract_all()

    # 2. Clear previous warehouse records
    print("\nPreparing warehouse...")

    with warehouse_engine.begin() as conn:
        conn.execute(text("""
            TRUNCATE TABLE
                fact_repayment,
                fact_loan,
                dim_loan_status,
                dim_date,
                dim_loan_type,
                dim_branch,
                dim_borrower
            RESTART IDENTITY CASCADE;
        """))

    # 3. Transform dimensions
    borrowers = transform_borrowers(data["borrowers"])
    branches = transform_branches(data["branches"])
    loan_types = transform_loan_types(data["loan_types"])
    statuses = transform_statuses(data["loans"])
    dates = transform_dates(data)

    # 4. Load dimensions
    print("\nLoading dimensions...")

    load_table(borrowers, "dim_borrower")
    load_table(branches, "dim_branch")
    load_table(loan_types, "dim_loan_type")
    load_table(statuses, "dim_loan_status")
    load_table(dates, "dim_date")

    # 5. Retrieve generated warehouse keys
    borrower_keys = pd.read_sql(
        "SELECT borrower_id, borrower_key FROM dim_borrower",
        warehouse_engine
    )
    branch_keys = pd.read_sql(
        "SELECT branch_id, branch_key FROM dim_branch",
        warehouse_engine
    )
    type_keys = pd.read_sql(
        "SELECT loan_type_id, loan_type_key FROM dim_loan_type",
        warehouse_engine
    )
    status_keys = pd.read_sql(
        "SELECT status_name, status_key FROM dim_loan_status",
        warehouse_engine
    )

    borrower_map = dict(zip(
        borrower_keys["borrower_id"],
        borrower_keys["borrower_key"]
    ))

    branch_map = dict(zip(
        branch_keys["branch_id"],
        branch_keys["branch_key"]
    ))

    type_map = dict(zip(
        type_keys["loan_type_id"],
        type_keys["loan_type_key"]
    ))

    status_map = dict(zip(
        status_keys["status_name"],
        status_keys["status_key"]
    ))

    # 6. Transform fact tables
    print("\nTransforming fact tables...")

    fact_loans = transform_loans(
        data, borrower_map, branch_map,
        type_map, status_map
    )

    fact_repayments = transform_repayments(
        data, borrower_map, branch_map
    )

    # 7. Load fact tables
    print("\nLoading fact tables...")

    load_table(fact_loans, "fact_loan")
    load_table(fact_repayments, "fact_repayment")

    print("\n========== ETL COMPLETED SUCCESSFULLY ==========")


if __name__ == "__main__":
    run_etl()
