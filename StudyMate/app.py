import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
import calendar

import database as db
from pages import study_planner, expense_tracker, budget, reports

st.set_page_config(page_title="StudyMate", page_icon="🎓", layout="wide",
                   initial_sidebar_state="expanded")
db.init_db()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family: 'Inter', sans-serif;}
.stApp {background: linear-gradient(135deg,#faf9ff 0%,#f5f1ff 100%);}
section[data-testid="stSidebar"] {background: #24143f;}
section[data-testid="stSidebar"] * {color: #ffffff !important;}
section[data-testid="stSidebar"] .stRadio label {padding: 9px 12px; border-radius: 10px;}
div[data-testid="stMetric"] {background:#ffffff; padding:18px; border:1px solid #eee8fb;
 border-radius:16px; box-shadow:0 5px 18px rgba(56,31,94,.06);}
div.stButton > button {border-radius:10px; font-weight:600;}
.study-card {background:white;border:1px solid #eee8fb;border-radius:16px;padding:16px 18px;
 margin:7px 0;box-shadow:0 4px 15px rgba(56,31,94,.045);}
.small-muted {color:#77718a;font-size:13px;}
h1,h2,h3 {color:#2d1b4e;}
</style>
""", unsafe_allow_html=True)

def money(value):
    return f"₹{value:,.2f}"

def current_month():
    return date.today().strftime("%Y-%m")

def dashboard():
    today = date.today()
    tasks = db.get_tasks()
    expenses = db.get_expenses()
    month_expenses = expenses[expenses["expense_date"].astype(str).str.startswith(current_month())] if not expenses.empty else expenses
    total_tasks = len(tasks)
    completed = int(tasks["completed"].sum()) if total_tasks else 0
    pending = total_tasks - completed
    progress = completed / total_tasks if total_tasks else 0
    spent = float(month_expenses["amount"].sum()) if not month_expenses.empty else 0
    monthly_budget = db.get_budget(current_month())
    remaining = monthly_budget - spent

    st.title("👋 Welcome to StudyMate!")
    st.caption(f"Your student productivity space · {today.strftime('%A, %d %B %Y')}")
    st.markdown("### Your overview")
    cols = st.columns(4)
    cols[0].metric("📚 Total tasks", total_tasks)
    cols[1].metric("✅ Completed", completed)
    cols[2].metric("⏳ Pending", pending)
    cols[3].metric("🎯 Study progress", f"{progress*100:.0f}%")
    cols = st.columns(3)
    cols[0].metric("💸 Monthly expenses", money(spent))
    cols[1].metric("🎯 Monthly budget", money(monthly_budget) if monthly_budget else "Not set")
    cols[2].metric("💰 Remaining budget", money(remaining) if monthly_budget else "—",
                  delta="Over budget" if monthly_budget and remaining < 0 else None,
                  delta_color="inverse")

    left, right = st.columns([1.05, 1])
    with left:
        st.markdown("### 📖 Study progress")
        st.progress(progress, text=f"{progress*100:.0f}% completed")
        st.markdown("### 🔔 Upcoming tasks")
        if tasks.empty:
            st.info("No tasks yet. Add your first task in Study Planner.")
        else:
            upcoming = tasks[(tasks["completed"] == 0) & (tasks["due_date"] >= today.isoformat())].head(5)
            if upcoming.empty:
                st.success("You're all caught up! No upcoming pending tasks.")
            for _, row in upcoming.iterrows():
                st.markdown(f"""<div class="study-card"><b>{row['title']}</b>
                <div class="small-muted">{row['subject']} · Due {row['due_date']} · {row['priority']} priority</div></div>""",
                            unsafe_allow_html=True)
    with right:
        st.markdown("### 📊 Spending by category")
        if month_expenses.empty:
            st.info("Add expenses to see your spending breakdown.")
        else:
            grouped = month_expenses.groupby("category", as_index=False)["amount"].sum()
            fig = px.pie(grouped, names="category", values="amount", hole=.62,
                         color_discrete_sequence=px.colors.sequential.Purples)
            fig.update_layout(margin=dict(t=10,b=10,l=5,r=5), legend_title="")
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("### 🧾 Recent expenses")
        if expenses.empty:
            st.caption("No expenses recorded yet.")
        else:
            for _, row in expenses.head(4).iterrows():
                st.markdown(f"""<div class="study-card"><b>{row['description']}</b>
                <span style="float:right;color:#6038a0;font-weight:700">{money(row['amount'])}</span>
                <div class="small-muted">{row['category']} · {row['expense_date']}</div></div>""",
                            unsafe_allow_html=True)

    st.markdown("### ⚡ Quick actions")
    q1, q2, q3 = st.columns(3)
    if q1.button("＋ Add study task", use_container_width=True):
        st.session_state["page"] = "Study Planner"
        st.rerun()
    if q2.button("＋ Add expense", use_container_width=True):
        st.session_state["page"] = "Expense Tracker"
        st.rerun()
    if q3.button("⚙ Manage budget", use_container_width=True):
        st.session_state["page"] = "Budget"
        st.rerun()

with st.sidebar:
    st.markdown("# 🎓 StudyMate")
    st.caption("Plan smarter. Spend wiser.")
    st.divider()
    pages = ["Dashboard", "Study Planner", "Expense Tracker", "Budget", "Reports & Analytics"]
    if "page" not in st.session_state:
        st.session_state["page"] = "Dashboard"
    selected = st.radio("NAVIGATION", pages, key="page")
    st.divider()
    st.caption("✨ Small steps, big progress.")
    st.caption("Your data is saved on this device.")

if selected == "Dashboard":
    dashboard()
elif selected == "Study Planner":
    study_planner.render()
elif selected == "Expense Tracker":
    expense_tracker.render()
elif selected == "Budget":
    budget.render()
elif selected == "Reports & Analytics":
    reports.render()
