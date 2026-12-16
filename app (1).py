from datetime import date
import streamlit as st
from tracker import CATEGORIES, ExpenseTracker
from visualizations import plot_category_breakdown, plot_monthly_trend


st.set_page_config(page_title="Expense Tracker", page_icon="💸", layout="wide")
st.title("💸 Personal Expense Tracker & Analytics")


@st.cache_resource
def get_tracker() -> ExpenseTracker:
    tracker = ExpenseTracker("expenses.db")
    tracker.seed_sample_data()
    return tracker


tracker = get_tracker()

with st.sidebar:
    st.header("Add New Expense")
    with st.form("expense_form", clear_on_submit=True):
        exp_date = st.date_input("Date", value=date.today())
        category = st.selectbox("Category", options=CATEGORIES)
        amount = st.number_input("Amount ($)", min_value=0.01, step=1.00, format="%.2f")
        description = st.text_input("Description", placeholder="e.g., Grocery run")
        submitted = st.form_submit_button("Add Expense", type="primary", use_container_width=True)

        if submitted:
            tracker.add_expense(
                amount=amount,
                category=category,
                description=description,
                expense_date=exp_date,
            )
            st.success("Expense added!")
            st.rerun()

df = tracker.get_expenses_df()
cat_df = tracker.category_summary()
month_df = tracker.monthly_summary()

total_spent = float(df["amount"].sum()) if not df.empty else 0.0
avg_expense = float(df["amount"].mean()) if not df.empty else 0.0
top_category = str(cat_df.iloc[0]["category"]) if not cat_df.empty else "N/A"

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Spent", f"${total_spent:,.2f}")
col2.metric("Transactions", f"{len(df)}")
col3.metric("Average Expense", f"${avg_expense:,.2f}")
col4.metric("Top Category", top_category)

st.divider()
st.subheader("Spending Visualizations")
st.pyplot(plot_category_breakdown(cat_df))
st.pyplot(plot_monthly_trend(month_df))

st.divider()
st.subheader("Expense History")
if df.empty:
    st.info("No expenses logged yet. Use the sidebar to add your first expense.")
else:
    display_df = df.copy()
    display_df["expense_date"] = display_df["expense_date"].dt.strftime("%Y-%m-%d")
    st.dataframe(
        display_df.rename(
            columns={
                "id": "ID",
                "expense_date": "Date",
                "category": "Category",
                "description": "Description",
                "amount": "Amount ($)",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    del_col1, del_col2 = st.columns([1, 4])
    with del_col1:
        delete_id = st.number_input("Expense ID to delete", min_value=1, step=1)
        if st.button("Delete Expense"):
            if tracker.delete_expense(int(delete_id)):
                st.success(f"Deleted expense #{int(delete_id)}")
                st.rerun()
            else:
                st.warning("Expense ID not found.")
