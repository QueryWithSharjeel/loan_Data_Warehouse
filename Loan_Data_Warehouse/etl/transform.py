
import pandas as pd

AS_OF_DATE = pd.Timestamp("2026-12-27")


def transform_borrowers(df):
    df = df.copy()
    df["full_name"] = (
        df["first_name"].fillna("") + " " +
        df["last_name"].fillna("")
    ).str.strip()

    return df[[
        "borrower_id", "full_name", "gender",
        "date_of_birth", "city", "monthly_income",
        "employment_type", "registration_date"
    ]]


def transform_branches(df):
    return df[[
        "branch_id", "branch_name", "city",
        "region", "manager_name", "branch_status"
    ]].copy()


def transform_loan_types(df):
    return df[[
        "loan_type_id", "loan_type_name", "interest_rate",
        "max_loan_amount", "duration_months", "description"
    ]].copy()


def transform_statuses(df):
    return pd.DataFrame({
        "status_name": sorted(df["loan_status"].dropna().unique())
    })


def transform_dates(data):
    dates = set()

    columns = [
        ("loan_applications", "application_date"),
        ("loans", "disbursement_date"),
        ("loan_installments", "due_date"),
        ("payments", "payment_date")
    ]

    for table, column in columns:
        values = pd.to_datetime(data[table][column]).dropna()
        dates.update(values.dt.date)

    df = pd.DataFrame({"full_date": sorted(dates)})

    df["date_key"] = pd.to_datetime(
        df["full_date"]
    ).dt.strftime("%Y%m%d").astype(int)

    df["day"] = pd.to_datetime(df["full_date"]).dt.day
    df["month"] = pd.to_datetime(df["full_date"]).dt.month
    df["month_name"] = pd.to_datetime(
        df["full_date"]
    ).dt.strftime("%B")
    df["quarter"] = pd.to_datetime(
        df["full_date"]
    ).dt.quarter
    df["year"] = pd.to_datetime(df["full_date"]).dt.year
    df["day_of_week"] = pd.to_datetime(
        df["full_date"]
    ).dt.strftime("%A")

    return df[[
        "date_key", "full_date", "day", "month",
        "month_name", "quarter", "year", "day_of_week"
    ]]


def transform_loans(data, borrower_map, branch_map,
                    type_map, status_map):

    df = data["loans"].merge(
        data["loan_applications"],
        on="application_id",
        suffixes=("_loan", "_application")
    )

    df["borrower_key"] = df["borrower_id"].map(borrower_map)
    df["branch_key"] = df["branch_id"].map(branch_map)
    df["loan_type_key"] = df["loan_type_id"].map(type_map)
    df["status_key"] = df["loan_status"].map(status_map)

    df["application_date_key"] = pd.to_datetime(
        df["application_date"]
    ).dt.strftime("%Y%m%d").astype(int)

    df["disbursement_date_key"] = pd.to_datetime(
        df["disbursement_date"]
    ).dt.strftime("%Y%m%d").astype(int)

    return df[[
        "loan_id", "borrower_key", "branch_key",
        "loan_type_key", "status_key",
        "application_date_key", "disbursement_date_key",
        "loan_amount", "interest_rate", "duration_months"
    ]]


def transform_repayments(data, borrower_map, branch_map):

    df = data["loan_installments"].merge(
        data["loans"][["loan_id", "application_id"]],
        on="loan_id"
    )

    df = df.merge(
        data["loan_applications"][[
            "application_id", "borrower_id", "branch_id"
        ]],
        on="application_id"
    )

    paid = (
        data["payments"]
        .groupby("installment_id")["amount_paid"]
        .sum()
    )

    df["amount_paid"] = (
        df["installment_id"].map(paid).fillna(0)
    )

    df["outstanding_amount"] = (
        df["installment_amount"] - df["amount_paid"]
    ).clip(lower=0)

    due_dates = pd.to_datetime(df["due_date"])

    df["days_overdue"] = (
        AS_OF_DATE - due_dates
    ).dt.days.clip(lower=0)

    df.loc[
        df["outstanding_amount"] == 0,
        "days_overdue"
    ] = 0

    df["due_date_key"] = due_dates.dt.strftime(
        "%Y%m%d"
    ).astype(int)

    df["borrower_key"] = df["borrower_id"].map(borrower_map)
    df["branch_key"] = df["branch_id"].map(branch_map)

    return df[[
        "installment_id", "loan_id",
        "borrower_key", "branch_key",
        "due_date_key", "installment_amount",
        "amount_paid", "outstanding_amount",
        "installment_status", "days_overdue"
    ]]
