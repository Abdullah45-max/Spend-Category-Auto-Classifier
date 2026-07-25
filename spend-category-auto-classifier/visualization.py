"""Reusable Matplotlib/Seaborn/Plotly visualizations."""
from __future__ import annotations
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import pandas as pd
import numpy as np
from utils import REPORT_DIR, CATEGORIES, ensure_directories

class Visualizer:
    def __init__(self) -> None:
        ensure_directories(); sns.set_theme(style="darkgrid", palette="mako")
    def save_all(self, data: pd.DataFrame, comparison: pd.DataFrame | None = None, confusion: np.ndarray | None = None) -> dict:
        category = "Predicted Category" if "Predicted Category" in data else "Category"; expenses = data[data["Transaction Type"] == "Debit"].copy()
        totals = expenses.groupby(category)["Amount"].sum().sort_values(ascending=False)
        paths = {}
        def finish(name):
            path = REPORT_DIR / name; plt.tight_layout(); plt.savefig(path, dpi=160, bbox_inches="tight"); plt.close(); paths[name] = path
        plt.figure(figsize=(8, 6)); totals.plot.pie(autopct="%1.1f%%", ylabel=""); plt.title("Category Distribution"); finish("category_distribution.png")
        plt.figure(figsize=(10, 6)); totals.head(10).sort_values().plot.barh(color="#20c997"); plt.title("Top Spending Categories"); plt.xlabel("Amount"); finish("spending_by_category.png")
        trend = expenses.assign(Month=expenses["Date"].dt.to_period("M").astype(str)).groupby("Month")["Amount"].sum()
        plt.figure(figsize=(10, 5)); trend.plot(marker="o", color="#5dade2"); plt.title("Monthly Expense Trend"); plt.ylabel("Amount"); finish("monthly_trend.png")
        heat = expenses.pivot_table(index=expenses["Date"].dt.day_name(), columns=expenses["Date"].dt.month_name(), values="Amount", aggfunc="sum", fill_value=0)
        plt.figure(figsize=(10, 6)); sns.heatmap(heat, cmap="mako", annot=True, fmt=".0f"); plt.title("Spending Heatmap"); finish("spending_heatmap.png")
        if comparison is not None:
            plt.figure(figsize=(9, 5)); sns.barplot(data=comparison, x="Model", y="F1 Score", hue="Model", legend=False); plt.ylim(0, 1); plt.xticks(rotation=12); plt.title("Model Comparison"); finish("model_comparison.png")
        if confusion is not None:
            plt.figure(figsize=(12, 10)); sns.heatmap(confusion, cmap="Blues", xticklabels=CATEGORIES, yticklabels=CATEGORIES); plt.title("Best Model Confusion Matrix"); plt.xlabel("Predicted"); plt.ylabel("Actual"); finish("confusion_matrix.png")
        px.bar(totals.reset_index(), x=category, y="Amount", title="Interactive Spending by Category", template="plotly_dark").write_html(REPORT_DIR / "interactive_spending.html")
        return paths
