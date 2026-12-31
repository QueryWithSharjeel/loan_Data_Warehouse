import pandas as pd
import plotly.express as px
import streamlit as st

from database import fetch_data

st.set_page_config(page_title="Loan Analytics System", page_icon="🏦", layout="wide")

LOANS_SQL = """
SELECT f.loan_id, f.loan_amount, f.interest_rate, f.duration_months,
       b.full_name, b.city AS borrower_city, b.employment_type,
       br.branch_name, br.region,
       lt.loan_type_name, s.status_name,
       d.full_date AS application_date, d.year
FROM fact_loan f
LEFT JOIN dim_borrower b ON f.borrower_key = b.borrower_key
LEFT JOIN dim_branch br ON f.branch_key = br.branch_key
LEFT JOIN dim_loan_type lt ON f.loan_type_key = lt.loan_type_key
LEFT JOIN dim_loan_status s ON f.status_key = s.status_key
LEFT JOIN dim_date d ON f.application_date_key = d.date_key
"""

REPAYMENTS_SQL = """
SELECT r.installment_id, r.loan_id, r.installment_amount, r.amount_paid,
       r.outstanding_amount, r.installment_status, r.days_overdue,
       d.full_date AS due_date
FROM fact_repayment r
LEFT JOIN dim_date d ON r.due_date_key = d.date_key
"""


@st.cache_data(ttl=300)
def load_data():
    loans = fetch_data(LOANS_SQL)
    repayments = fetch_data(REPAYMENTS_SQL)
    loans["application_date"] = pd.to_datetime(loans["application_date"])
    repayments["due_date"] = pd.to_datetime(repayments["due_date"])
    return loans, repayments


try:
    loans, repayments = load_data()
except Exception as e:
    st.error(f"Could not load data from the warehouse: {e}")
    st.stop()

# ---------- Sidebar ----------
st.sidebar.title("🏦 Loan Analytics")
page = st.sidebar.radio("Page", ["Overview", "Repayments", "Loan records"])

st.sidebar.subheader("Filters")
filters = {
    "Branch": "branch_name",
    "Loan type": "loan_type_name",
    "Loan status": "status_name",
    "Application year": "year",
}
for label, column in filters.items():
    options = sorted(loans[column].dropna().unique())
    chosen = st.sidebar.multiselect(label, options, placeholder="All")
    if chosen:
        loans = loans[loans[column].isin(chosen)]

if st.sidebar.button("Refresh data"):
    load_data.clear()
    st.rerun()

repayments = repayments[repayments["loan_id"].isin(loans["loan_id"])]

if loans.empty:
    st.warning("No loans match these filters. Remove a filter to see data.")
    st.stop()

# ---------- Pages ----------
if page == "Overview":
    st.title("Loan distribution overview")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total loans", f"{loans['loan_id'].nunique():,}")
    c2.metric("Total loan amount (PKR)", f"{loans['loan_amount'].sum():,.0f}")
    c3.metric("Average loan (PKR)", f"{loans['loan_amount'].mean():,.0f}")
    c4.metric("Borrowers", f"{loans['full_name'].nunique():,}")

    left, right = st.columns(2)
    by_type = loans.groupby("loan_type_name", as_index=False)["loan_amount"].sum()
    left.plotly_chart(px.pie(by_type, names="loan_type_name", values="loan_amount",
                             hole=0.5, title="Amount by loan type"))

    by_branch = (loans.groupby("branch_name", as_index=False)["loan_amount"].sum()
                 .sort_values("loan_amount", ascending=False))
    right.plotly_chart(px.bar(by_branch, x="branch_name", y="loan_amount",
                              title="Amount by branch"))

    monthly = (loans.dropna(subset=["application_date"])
               .groupby(pd.Grouper(key="application_date", freq="MS"))["loan_amount"]
               .sum().reset_index())
    st.plotly_chart(px.line(monthly, x="application_date", y="loan_amount",
                            markers=True, title="Loan amount by application month"))

elif page == "Repayments":
    st.title("Repayment analysis")

    total = repayments["installment_amount"].sum()
    paid = repayments["amount_paid"].sum()
    overdue = repayments[(repayments["days_overdue"] > 0)
                         & (repayments["outstanding_amount"] > 0)]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Amount paid (PKR)", f"{paid:,.0f}")
    c2.metric("Outstanding (PKR)", f"{repayments['outstanding_amount'].sum():,.0f}")
    c3.metric("Share of scheduled amount paid", f"{paid / total:.1%}" if total else "N/A")
    c4.metric("Overdue amount (PKR)", f"{overdue['outstanding_amount'].sum():,.0f}")

    by_status = repayments["installment_status"].value_counts().reset_index()
    st.plotly_chart(px.bar(by_status, x="installment_status", y="count",
                           title="Installments by status"))

    st.subheader("Overdue borrowers")
    if overdue.empty:
        st.success("No overdue installments for these filters.")
    else:
        late = overdue.merge(loans[["loan_id", "full_name", "branch_name"]], on="loan_id")
        late = (late.groupby(["loan_id", "full_name", "branch_name"], as_index=False)
                .agg(overdue_installments=("installment_id", "count"),
                     overdue_amount=("outstanding_amount", "sum"),
                     max_days_overdue=("days_overdue", "max"))
                .sort_values("overdue_amount", ascending=False))
        st.dataframe(late, hide_index=True)

else:
    st.title("Loan records")
    search = st.text_input("Search by borrower name")
    view = loans
    if search:
        view = view[view["full_name"].str.contains(search, case=False, na=False, regex=False)]
    st.dataframe(view.drop(columns="year"), hide_index=True)
    st.download_button("Download CSV", view.to_csv(index=False), "loans.csv", "text/csv")