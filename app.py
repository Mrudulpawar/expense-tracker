# app.py  ->  the Streamlit website. Run with:  streamlit run app.py
from datetime import date
import matplotlib.pyplot as plt
import streamlit as st

import database as db
import analytics as an
import charts as ch

st.set_page_config(page_title="Expense Tracker", page_icon="💰", layout="wide")


def show_chart(fig):
    """Show a matplotlib chart in Streamlit."""
    st.pyplot(fig)
    plt.close(fig)


def money(x):
    return f"₹{x:,.2f}"


def choose_transaction(df):
    """Dropdown to pick one transaction. Returns that row (or None)."""
    if df.empty:
        st.info("No transactions yet.")
        return None
    labels = {}
    for r in df.itertuples():
        labels[f"{r.type} | ID {r.id} | {r.date:%Y-%m-%d} | {r.category} | {money(r.amount)}"] = r
    return labels[st.selectbox("Select a transaction", list(labels.keys()))]


# =============== PAGE 5: DASHBOARD ===============
def dashboard_page(df):
    st.title("📊 Dashboard")
    if df.empty:
        st.info("No data yet. Open 'Add Transaction' to start.")
        return

    info = an.totals(df)                      # total income, expense, savings, savings rate

    # ---- 4 summary cards ----
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Income", money(info["income"]))
    c2.metric("Total Expenses", money(info["expense"]))
    c3.metric("Savings", money(info["savings"]))
    c4.metric("Savings Rate", f"{info['savings_rate']:.1f}%")

    # ---- 2 charts ----
    left, right = st.columns(2)
    with left:
        if info["expense"] > 0:
            show_chart(ch.category_pie_chart(df))       # where did the money go?
    with right:
        show_chart(ch.income_vs_expense_chart(an.monthly_summary(df)))   # month-wise comparison


# =============== PAGE 1: ADD (Create) ===============
def add_page(user_id):
    st.title("➕ Add Transaction")
    txn_type = st.radio("Type", ["Expense", "Income"], horizontal=True)
    categories = db.get_categories(txn_type)

    category = st.selectbox("Category", categories, format_func=lambda c: c["name"])
    amount = st.number_input("Amount (₹)", min_value=1.0, value=100.0, step=10.0)
    txn_date = st.date_input("Date", value=date.today())
    description = st.text_input("Description (optional)")

    if st.button("Save", type="primary"):
        db.add_transaction(user_id, txn_type, category["category_id"], amount, description, txn_date)
        st.success(f"{txn_type} of {money(amount)} saved!")

    with st.expander("Add a new category"):
        new_name = st.text_input("New category name")
        if st.button("Add category") and new_name.strip() != "":
            db.add_category(new_name.strip(), txn_type)
            st.session_state["msg"] = "Category added."
            st.rerun()


# =============== PAGE 2: VIEW + SEARCH + FILTER (Read) ===============
def view_page(df):
    st.title("📋 All Transactions")
    if df.empty:
        st.info("No transactions yet.")
        return

    c1, c2 = st.columns(2)
    types = c1.multiselect("Type", ["Income", "Expense"], default=["Income", "Expense"])
    cats = c2.multiselect("Category", sorted(df["category"].unique()))
    search = st.text_input("🔍 Search in description or category")
    dates = st.date_input("Date range", value=(df["date"].min().date(), df["date"].max().date()))

    result = df[df["type"].isin(types)]                       # filter by type
    if len(cats) > 0:
        result = result[result["category"].isin(cats)]        # filter by category
    if search != "":
        found = result["description"].str.contains(search, case=False) | result["category"].str.contains(search, case=False)
        result = result[found]                                # search text
    if len(dates) == 2:
        result = result[(result["date"].dt.date >= dates[0]) & (result["date"].dt.date <= dates[1])]

    table = result[["id", "type", "date", "category", "amount", "description"]].copy()
    table["date"] = table["date"].dt.date
    st.write(f"Showing {len(table)} transactions")
    st.dataframe(table, use_container_width=True, hide_index=True)


# =============== PAGE 3: UPDATE ===============
def update_page(user_id, df):
    st.title("✏️ Update Transaction")
    row = choose_transaction(df)
    if row is None:
        return

    categories = db.get_categories(row.type)
    names = [c["name"] for c in categories]
    key = f"{row.type}{row.id}"                      # unique key so old values reset when selection changes

    new_cat = st.selectbox("Category", categories, index=names.index(row.category),
                           format_func=lambda c: c["name"], key="cat" + key)
    new_amount = st.number_input("Amount (₹)", min_value=1.0, value=float(row.amount), key="amt" + key)
    new_date = st.date_input("Date", value=row.date.date(), key="dt" + key)
    new_desc = st.text_input("Description", value=row.description, key="ds" + key)

    if st.button("Update", type="primary"):
        db.update_transaction(user_id, row.type, row.id, new_cat["category_id"], new_amount, new_desc, new_date)
        st.session_state["msg"] = "Transaction updated."
        st.rerun()


# =============== PAGE 4: DELETE (with confirmation) ===============
def delete_page(user_id, df):
    st.title("🗑️ Delete Transaction")
    row = choose_transaction(df)
    if row is None:
        return

    st.warning("Deleting is permanent and cannot be undone.")
    sure = st.checkbox("Yes, I am sure I want to delete this transaction")
    if st.button("Delete", disabled=not sure):
        db.delete_transaction(user_id, row.type, row.id)
        st.session_state["msg"] = "Transaction deleted."
        st.rerun()


# =============== MAIN PROGRAM ===============
try:
    users = db.get_users()
except Exception as error:
    st.error("Cannot connect to MySQL. Check config.py and run: python setup_db.py")
    st.write(error)
    st.stop()

st.sidebar.title("💰 Expense Tracker")

with st.sidebar.expander("➕ Create new user", expanded=(len(users) == 0)):
    new_name = st.text_input("Name")
    new_email = st.text_input("Email")
    if st.button("Create user"):
        if new_name.strip() != "" and "@" in new_email:
            try:
                db.add_user(new_name.strip(), new_email.strip())
                st.rerun()
            except Exception:
                st.error("This email already exists.")
        else:
            st.error("Enter a name and a valid email.")

if len(users) == 0:
    st.info("👈 Create your first user in the sidebar.")
    st.stop()

user = st.sidebar.selectbox("User", users, format_func=lambda u: u["name"])
page = st.sidebar.radio("Menu", ["Add Transaction", "View Transactions", "Update Transaction",
                                 "Delete Transaction", "Dashboard"])

user_id = user["user_id"]
data = db.get_transactions(user_id)           # load fresh data from MySQL

if "msg" in st.session_state:                 # message saved before st.rerun()
    st.success(st.session_state.pop("msg"))

if page == "Add Transaction":
    add_page(user_id)
elif page == "View Transactions":
    view_page(data)
elif page == "Update Transaction":
    update_page(user_id, data)
elif page == "Delete Transaction":
    delete_page(user_id, data)
else:
    dashboard_page(data)
