import streamlit as st
import pandas as pd
from datetime import date
import database as db

CATEGORIES = ["Food", "Travel", "Education", "Shopping", "Entertainment", "Other"]

def render():
    st.title("💸 Expense Tracker")
    st.caption("Keep track of everyday spending in Indian Rupees.")
    with st.container(border=True):
        st.subheader("＋ Add an expense")
        with st.form("add_expense_form", clear_on_submit=True):
            description = st.text_input("Expense description *", placeholder="e.g. Lunch at college")
            c1, c2, c3 = st.columns(3)
            amount = c1.number_input("Amount (₹) *", min_value=0.0, value=0.0, step=10.0, format="%.2f")
            category = c2.selectbox("Category", CATEGORIES)
            expense_date = c3.date_input("Date", value=date.today())
            submitted = st.form_submit_button("Save expense", type="primary", use_container_width=True)
            if submitted:
                try:
                    db.add_expense(description, amount, category, expense_date)
                    st.success("Expense saved successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

    expenses = db.get_expenses()
    st.subheader("Expense history")
    if expenses.empty:
        st.info("No expenses yet. Add your first expense above.")
        return
    c1, c2 = st.columns(2)
    category_filter = c1.selectbox("Category filter", ["All"] + CATEGORIES)
    months = sorted(expenses["expense_date"].astype(str).str[:7].unique(), reverse=True)
    month_filter = c2.selectbox("Month filter", ["All"] + months)
    filtered = expenses.copy()
    if category_filter != "All":
        filtered = filtered[filtered["category"] == category_filter]
    if month_filter != "All":
        filtered = filtered[filtered["expense_date"].astype(str).str.startswith(month_filter)]
    st.metric("Filtered total", f"₹{filtered['amount'].sum():,.2f}")
    st.dataframe(filtered.rename(columns={"description":"Description","amount":"Amount (₹)",
        "category":"Category","expense_date":"Date"})[["Description","Amount (₹)","Category","Date"]],
        use_container_width=True, hide_index=True)
    expense_map = {f"#{int(r.id)} · {r.description} · ₹{r.amount:.2f}": int(r.id)
                   for r in filtered.itertuples()}
    if not expense_map:
        return
    selected = st.selectbox("Choose an expense to edit or delete", list(expense_map))
    expense_id = expense_map[selected]
    row = expenses[expenses["id"] == expense_id].iloc[0]
    with st.container(border=True):
        a, b = st.columns(2)
        if a.button("Delete selected expense", use_container_width=True):
            db.delete_expense(expense_id)
            st.success("Expense deleted.")
            st.rerun()
        with st.expander("✏️ Edit selected expense"):
            with st.form(f"edit_expense_{expense_id}"):
                new_description = st.text_input("Description", value=row["description"])
                new_amount = st.number_input("Amount (₹)", min_value=0.01,
                    value=max(0.01,float(row["amount"])), step=10.0)
                new_category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(row["category"]))
                new_date = st.date_input("Date", value=date.fromisoformat(str(row["expense_date"])))
                save = st.form_submit_button("Save changes", type="primary")
                if save:
                    try:
                        db.update_expense(expense_id,new_description,new_amount,new_category,new_date)
                        st.success("Expense updated.")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
