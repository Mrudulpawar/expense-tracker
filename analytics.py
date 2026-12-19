# analytics.py  ->  small Pandas calculations used by the Dashboard
import pandas as pd


def totals(df):
    """Total income, total expense, savings and savings rate (%)."""
    income = df[df["type"] == "Income"]["amount"].sum()
    expense = df[df["type"] == "Expense"]["amount"].sum()
    savings = income - expense
    if income > 0:
        savings_rate = savings / income * 100
    else:
        savings_rate = 0
    return {"income": income, "expense": expense, "savings": savings, "savings_rate": savings_rate}


def monthly_summary(df):
    """Total income and expense for every month (groupby month + sum)."""
    income = df[df["type"] == "Income"].groupby("month")["amount"].sum()
    expense = df[df["type"] == "Expense"].groupby("month")["amount"].sum()
    result = pd.DataFrame({"Income": income, "Expense": expense}).fillna(0)
    result = result.sort_index()
    result.index.name = "month"
    return result.reset_index()
