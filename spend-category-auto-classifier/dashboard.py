"""Analytics and explainable finance insights."""
from __future__ import annotations
import pandas as pd

class FinanceInsights:
    @staticmethod
    def generate(data: pd.DataFrame) -> dict:
        category = "Predicted Category" if "Predicted Category" in data else "Category"; debit = data[data["Transaction Type"] == "Debit"].copy()
        totals = debit.groupby(category)["Amount"].sum().sort_values(ascending=False)
        monthly = debit.assign(Month=debit["Date"].dt.to_period("M").astype(str)).groupby("Month")["Amount"].sum()
        threshold = debit["Amount"].mean() + 2 * debit["Amount"].std()
        unusual = debit[debit["Amount"] > threshold].sort_values("Amount", ascending=False)
        highest = totals.index[0] if not totals.empty else "N/A"
        opportunity = totals.iloc[0] * .1 if not totals.empty else 0
        return {"highest_category": highest, "highest_amount": float(totals.iloc[0]) if not totals.empty else 0, "monthly": monthly.to_dict(), "unusual": unusual, "recommendation": f"Set a 10% reduction target for {highest}; this could free about {opportunity:,.2f}.", "savings_opportunity": opportunity}
