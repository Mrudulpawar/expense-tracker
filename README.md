# Expense Tracker (Simple Version)

Python | Streamlit | MySQL | Pandas | Matplotlib

## Setup
1. Install Python and MySQL (start the MySQL server).
2. `pip install -r requirements.txt`
3. Open `config.py` and write YOUR MySQL password.
4. `python setup_db.py`   (creates database + 4 tables)
5. `streamlit run app.py`
6. Create a user in the sidebar and start adding transactions.

## Menu
1. Add Transaction    (Create)
2. View Transactions  (Read - with search and filters)
3. Update Transaction (Update)
4. Delete Transaction (Delete - with confirmation)
5. Dashboard          (4 summary cards + 2 charts)

## Files
| File | Job |
|---|---|
| schema.sql | SQL to create database and tables |
| config.py | MySQL host, user, password |
| database.py | MySQL connection + CRUD |
| analytics.py | Totals and monthly summary (Pandas) |
| charts.py | 2 Matplotlib charts |
| app.py | Streamlit pages |

## How the program flows (for viva)
Streamlit page -> database.py (SQL) -> MySQL -> pandas DataFrame -> analytics.py -> charts.py -> shown on page.

## Dashboard in one line each
- Total Income / Total Expenses: `sum()` of amount where type is Income / Expense.
- Savings = Income - Expenses.  Savings Rate = Savings / Income x 100.
- Pie chart: `groupby("category").sum()` of expenses.
- Bar chart: `groupby("month").sum()` of income and expenses.
