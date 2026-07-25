"""Feature creation used consistently for training and prediction."""
from __future__ import annotations
import pandas as pd
from preprocessing import BankStatementPreprocessor

class TransactionFeatureEngineer:
    numeric_features = ["Amount", "DayOfWeek", "Month", "TransactionFrequency"]
    categorical_features = ["Transaction Type"]

    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        result = data.copy()
        result["Text"] = result["Description"].map(BankStatementPreprocessor.normalize_text)
        result["DayOfWeek"] = result["Date"].dt.dayofweek
        result["Month"] = result["Date"].dt.month
        # Frequency measures repetitions of the same merchant-like description.
        result["TransactionFrequency"] = result.groupby("Text")["Text"].transform("size")
        return result
