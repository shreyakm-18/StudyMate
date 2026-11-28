import streamlit as st
from datetime import date
import calendar
import database as db

def render():
    st.title("🎯 Budget Management")
    st.caption("Set a monthly spending limit and keep your expenses under control.")
    today = date.today()
    months = []
    for offset in range(-6, 7):
        year = today.year + (today.month - 1 + offset) // 12
        month = (today.month - 1 + offset) % 12 + 1
        months.append((f"{calendar.month_name[month]} {year}", f"{year}-{month:02d}"))
    labels = [x[0] for x in months]
    month_keys = {x[0]:x[1] for x in months}
    selected_label = st.selectbox("Select month", labels, index=6)
    month_key = month_keys[selected_label]
    current_budget = db.get_budget(month_key)
    expenses = db.get_expenses()
    if expenses.empty:
        spent = 0.0
    else:
        spent = float(expenses[expenses["expense_date"].astype(str).str.startswith(month_key)]["amount"].sum())
    with st.container(border=True):
        st.subheader(f"Budget for {selected_label}")
        with st.form("budget_form"):
            amount = st.number_input("Monthly budget (₹)", min_value=0.0,
                value=float(current_budget), step=500.0, format="%.2f")
            save = st.form_submit_button("Save monthly budget", type="primary", use_container_width=True)
            if save:
                try:
                    db.save_budget(month_key, amount)
                    st.success("Budget saved.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
    remaining = current_budget - spent
    utilization = spent / current_budget if current_budget else 0
    c1,c2,c3 = st.columns(3)
    c1.metric("Monthly budget", f"₹{current_budget:,.2f}")
    c2.metric("Amount spent", f"₹{spent:,.2f}")
    c3.metric("Remaining", f"₹{remaining:,.2f}" if current_budget else "Set a budget",
              delta="Over budget" if current_budget and remaining < 0 else None,
              delta_color="inverse")
    if current_budget:
        st.subheader("Budget utilisation")
        st.progress(min(utilization,1.0), text=f"{utilization*100:.1f}% used")
        if remaining < 0:
            st.error(f"⚠️ You have exceeded your budget by ₹{abs(remaining):,.2f}.")
        elif utilization >= .8:
            st.warning("You have used at least 80% of your monthly budget.")
        else:
            st.success("You're within your monthly budget. Keep it up!")
    else:
        st.info("Set a budget above to start tracking your monthly spending.")
