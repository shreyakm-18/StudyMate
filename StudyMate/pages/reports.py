import streamlit as st
import pandas as pd
import plotly.express as px
import database as db

def render():
    st.title("📊 Reports & Analytics")
    st.caption("Understand your study habits and spending patterns.")
    tasks = db.get_tasks()
    expenses = db.get_expenses()
    st.subheader("💸 Monthly expenses")
    if expenses.empty:
        st.info("Add expenses to generate financial reports.")
    else:
        exp = expenses.copy()
        exp["month"] = exp["expense_date"].astype(str).str[:7]
        monthly = exp.groupby("month", as_index=False)["amount"].sum().sort_values("month")
        fig = px.bar(monthly, x="month", y="amount", text_auto=".2s",
                     labels={"month":"Month","amount":"Expenses (₹)"},
                     color="amount", color_continuous_scale="Purples")
        fig.update_layout(showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        left,right = st.columns(2)
        with left:
            st.markdown("#### Category-wise spending")
            category = exp.groupby("category", as_index=False)["amount"].sum()
            fig2 = px.pie(category, names="category", values="amount", hole=.55,
                          color_discrete_sequence=px.colors.sequential.Purples)
            st.plotly_chart(fig2, use_container_width=True)
        with right:
            st.markdown("#### Monthly financial summary")
            summary = monthly.rename(columns={"month":"Month","amount":"Total spent (₹)"})
            st.dataframe(summary, use_container_width=True, hide_index=True)
            st.metric("All-time expenses", f"₹{exp['amount'].sum():,.2f}")

    st.divider()
    st.subheader("📚 Study performance")
    if tasks.empty:
        st.info("Create study tasks to generate study analytics.")
    else:
        task_data = tasks.copy()
        task_data["Status"] = task_data["completed"].map({0:"Pending",1:"Completed"})
        left,right = st.columns(2)
        with left:
            st.markdown("#### Completed vs pending")
            status = task_data["Status"].value_counts().rename_axis("Status").reset_index(name="Tasks")
            fig3 = px.pie(status, names="Status", values="Tasks", hole=.55,
                          color_discrete_sequence=["#9b83d4","#5b3b91"])
            st.plotly_chart(fig3, use_container_width=True)
        with right:
            st.markdown("#### Subject-wise progress")
            subject = task_data.groupby("subject", as_index=False).agg(
                Total=("id","count"), Completed=("completed","sum"))
            subject["Pending"] = subject["Total"] - subject["Completed"]
            fig4 = px.bar(subject, x="subject", y=["Completed","Pending"], barmode="group",
                          labels={"subject":"Subject","value":"Tasks","variable":"Status"},
                          color_discrete_sequence=["#6b45a5","#c9b8ed"])
            st.plotly_chart(fig4, use_container_width=True)
        total = len(task_data)
        done = int(task_data["completed"].sum())
        st.metric("Overall study completion", f"{done/total*100:.1f}%" if total else "0%")
        st.progress(done/total if total else 0)
