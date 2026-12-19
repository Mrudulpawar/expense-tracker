# charts.py  ->  the 2 Dashboard charts using Matplotlib. Each function returns a figure.
import matplotlib.pyplot as plt


def category_pie_chart(df):
    """Pie chart: how much was spent on each category."""
    data = df[df["type"] == "Expense"].groupby("category")["amount"].sum()
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.pie(data.values, labels=data.index, autopct="%1.0f%%")
    ax.set_title("Expenses by Category")
    return fig


def income_vs_expense_chart(monthly):
    """Bar chart: income and expense of every month side by side."""
    fig, ax = plt.subplots(figsize=(7, 4))
    monthly.set_index("month")[["Income", "Expense"]].plot(kind="bar", ax=ax, color=["#2e9e6b", "#e0524d"])
    ax.set_title("Income vs Expense (Monthly)")
    ax.set_xlabel("")
    ax.set_ylabel("Amount (₹)")
    ax.tick_params(axis="x", rotation=45)
    return fig
