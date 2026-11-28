# StudyMate

A beginner-friendly student productivity app built with Python, Streamlit, SQLite, Pandas and Plotly.

## Run in VS Code

1. Install Python 3.10 or newer and VS Code.
2. Open this folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment:
   - Windows: `py -m venv .venv`
   - Activate: `.venv\Scripts\activate`
5. Install libraries: `python -m pip install -r requirements.txt`
6. Start app: `python -m streamlit run app.py`
7. A browser tab should open. If not, copy the Local URL printed in the terminal.

The SQLite database `studymate.db` is created automatically in this folder.

## Notes
- Data stays on the computer in `studymate.db`.
- Do not delete or move the database file if you want to keep your records.
- To back up your data, copy `studymate.db` somewhere safe.
