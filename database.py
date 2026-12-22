# database.py  ->  everything that talks to MySQL (CRUD = Create, Read, Update, Delete)
import mysql.connector
import pandas as pd
import config

def get_connection():
    """Open a connection to the MySQL database."""
    return mysql.connector.connect(
        host=config.DB_HOST,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME,
        port=config.DB_PORT,
        ssl_ca=config.DB_SSL_CA,
        ssl_verify_cert=True,
        use_pure=True
    )


def run_select(sql, values=()):
    """Run a SELECT query and return all rows (READ)."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, values)
    rows = cursor.fetchall()
    conn.close()
    return rows


def run_change(sql, values=()):
    """Run INSERT / UPDATE / DELETE and save the change."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, values)
    conn.commit()
    conn.close()


def table_info(txn_type):
    """Income and Expense are stored in different tables. Return (table, id column, date column)."""
    if txn_type == "Income":
        return "income", "income_id", "income_date"
    return "expenses", "expense_id", "expense_date"


# ---------------- Users ----------------
def get_users():
    return run_select("SELECT user_id, name, email FROM users ORDER BY name")


def add_user(name, email):
    run_change("INSERT INTO users (name, email) VALUES (%s, %s)", (name, email))


# ---------------- Categories ----------------
def get_categories(txn_type):
    return run_select("SELECT category_id, name FROM categories WHERE type = %s ORDER BY name", (txn_type,))


def add_category(name, txn_type):
    run_change("INSERT IGNORE INTO categories (name, type) VALUES (%s, %s)", (name, txn_type))


# ---------------- CREATE ----------------
def add_transaction(user_id, txn_type, category_id, amount, description, txn_date):
    table, id_col, date_col = table_info(txn_type)
    sql = f"INSERT INTO {table} (user_id, category_id, amount, description, {date_col}) VALUES (%s, %s, %s, %s, %s)"
    run_change(sql, (user_id, category_id, amount, description, txn_date))


# ---------------- READ ----------------
def get_transactions(user_id):
    """Return ALL income and expenses of a user in one pandas table."""
    columns = ["id", "txn_date", "category", "category_id", "amount", "description"]

    income_sql = """SELECT i.income_id, i.income_date, c.name, i.category_id, i.amount, i.description
                    FROM income i JOIN categories c ON i.category_id = c.category_id
                    WHERE i.user_id = %s"""
    expense_sql = """SELECT e.expense_id, e.expense_date, c.name, e.category_id, e.amount, e.description
                     FROM expenses e JOIN categories c ON e.category_id = c.category_id
                     WHERE e.user_id = %s"""

    income = pd.DataFrame([list(r.values()) for r in run_select(income_sql, (user_id,))], columns=columns)
    income["type"] = "Income"
    expense = pd.DataFrame([list(r.values()) for r in run_select(expense_sql, (user_id,))], columns=columns)
    expense["type"] = "Expense"

    df = pd.concat([income, expense], ignore_index=True)
    df = df.rename(columns={"txn_date": "date"})
    df["date"] = pd.to_datetime(df["date"])
    df["amount"] = df["amount"].astype(float)
    df["description"] = df["description"].fillna("")
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.strftime("%Y-%m")      # example: 2026-03
    return df.sort_values("date", ascending=False).reset_index(drop=True)


# ---------------- UPDATE ----------------
def update_transaction(user_id, txn_type, txn_id, category_id, amount, description, txn_date):
    table, id_col, date_col = table_info(txn_type)
    sql = (f"UPDATE {table} SET category_id=%s, amount=%s, description=%s, {date_col}=%s "
           f"WHERE {id_col}=%s AND user_id=%s")
    run_change(sql, (category_id, amount, description, txn_date, txn_id, user_id))


# ---------------- DELETE ----------------
def delete_transaction(user_id, txn_type, txn_id):
    table, id_col, date_col = table_info(txn_type)
    run_change(f"DELETE FROM {table} WHERE {id_col}=%s AND user_id=%s", (txn_id, user_id))
