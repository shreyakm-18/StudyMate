import streamlit as st
import pandas as pd
from datetime import date
import database as db

def render():
    st.title("📚 Study Planner")
    st.caption("Organise your subjects, stay ahead of deadlines and track your progress.")
    subjects = db.get_subjects()
    with st.expander("＋ Add a subject", expanded=False):
        with st.form("add_subject_form", clear_on_submit=True):
            subject_name = st.text_input("Subject name", placeholder="e.g. Engineering Mathematics")
            submitted = st.form_submit_button("Add subject", use_container_width=True)
            if submitted:
                try:
                    db.add_subject(subject_name)
                    st.success("Subject added!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not add subject: {e}")

    subjects = db.get_subjects()
    if subjects.empty:
        st.warning("Add a subject before creating a task.")
        return
    subject_options = {row["name"]: int(row["id"]) for _, row in subjects.iterrows()}
    with st.container(border=True):
        st.subheader("＋ Create a study task")
        with st.form("add_task_form", clear_on_submit=True):
            title = st.text_input("Task title *", placeholder="e.g. Revise Unit 2")
            description = st.text_area("Description", placeholder="Add a short note...")
            c1, c2, c3 = st.columns(3)
            subject_name = c1.selectbox("Subject", list(subject_options))
            due = c2.date_input("Due date", value=date.today())
            priority = c3.selectbox("Priority", ["High", "Medium", "Low"], index=1)
            submitted = st.form_submit_button("Add task", type="primary", use_container_width=True)
            if submitted:
                try:
                    db.add_task(title, description, subject_options[subject_name], due, priority)
                    st.success("Task added successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

    tasks = db.get_tasks()
    total = len(tasks)
    done = int(tasks["completed"].sum()) if total else 0
    st.subheader("Your tasks")
    m1, m2, m3 = st.columns(3)
    m1.metric("Total tasks", total)
    m2.metric("Completed", done)
    m3.metric("Completion", f"{done/total*100:.0f}%" if total else "0%")
    f1, f2 = st.columns(2)
    subject_filter = f1.selectbox("Filter by subject", ["All"] + list(subject_options.keys()))
    status_filter = f2.selectbox("Filter by status", ["All", "Pending", "Completed"])
    filtered = tasks.copy()
    if subject_filter != "All":
        filtered = filtered[filtered["subject"] == subject_filter]
    if status_filter == "Pending":
        filtered = filtered[filtered["completed"] == 0]
    elif status_filter == "Completed":
        filtered = filtered[filtered["completed"] == 1]
    if filtered.empty:
        st.info("No tasks match these filters.")
    else:
        st.dataframe(filtered[["title","subject","due_date","priority","completed"]].rename(
            columns={"title":"Task","subject":"Subject","due_date":"Due date","priority":"Priority","completed":"Completed"}),
            use_container_width=True, hide_index=True)
        st.caption("Completed is shown as 1 (yes) or 0 (no). Use the controls below to update a task.")
        task_map = {f"#{int(r.id)} · {r.title}": int(r.id) for r in filtered.itertuples()}
        chosen_label = st.selectbox("Choose a task to manage", list(task_map))
        chosen_id = task_map[chosen_label]
        row = tasks[tasks["id"] == chosen_id].iloc[0]
        with st.container(border=True):
            st.markdown(f"**Manage: {row['title']}**")
            c1, c2, c3 = st.columns(3)
            if c1.button("Mark complete" if not row["completed"] else "Mark pending", use_container_width=True):
                db.set_task_completed(chosen_id, not bool(row["completed"]))
                st.rerun()
            if c2.button("Delete task", type="secondary", use_container_width=True):
                db.delete_task(chosen_id)
                st.success("Task deleted.")
                st.rerun()
            with st.expander("✏️ Edit task"):
                subject_names = list(subject_options)
                current_subject = row["subject"] if row["subject"] in subject_names else subject_names[0]
                with st.form(f"edit_task_{chosen_id}"):
                    new_title = st.text_input("Task title", value=row["title"])
                    new_desc = st.text_area("Description", value=row["description"] or "")
                    new_subject = st.selectbox("Subject", subject_names, index=subject_names.index(current_subject))
                    new_due = st.date_input("Due date", value=date.fromisoformat(str(row["due_date"])))
                    new_priority = st.selectbox("Priority", ["High","Medium","Low"],
                        index=["High","Medium","Low"].index(row["priority"]))
                    new_completed = st.checkbox("Completed", value=bool(row["completed"]))
                    save = st.form_submit_button("Save changes", type="primary")
                    if save:
                        try:
                            db.update_task(chosen_id,new_title,new_desc,subject_options[new_subject],
                                           new_due,new_priority,new_completed)
                            st.success("Task updated.")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
