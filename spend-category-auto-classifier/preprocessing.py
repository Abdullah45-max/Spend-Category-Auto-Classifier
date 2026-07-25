"""Safe import and cleaning of bank statement files."""
from __future__ import annotations
import re
import pandas as pd
from utils import REQUIRED_COLUMNS

class BankStatementPreprocessor:
    def load(self, path: str) -> pd.DataFrame:
        data = pd.read_excel(path) if path.lower().endswith((".xlsx", ".xls")) else pd.read_csv(path)
        return self.clean(data)

    def clean(self, data: pd.DataFrame) -> pd.DataFrame:
        data = data.copy()
        missing = set(REQUIRED_COLUMNS) - set(data.columns)
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        data = data[REQUIRED_COLUMNS + [c for c in data.columns if c not in REQUIRED_COLUMNS]]
        data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
        data["Description"] = data["Description"].fillna("").astype(str).str.strip()
        data["Amount"] = (data["Amount"].astype(str).str.replace(r"[^0-9.\-]", "", regex=True)
                          .pipe(pd.to_numeric, errors="coerce").abs())
        data["Transaction Type"] = data["Transaction Type"].fillna("").astype(str).str.title()
        inferred = data["Description"].str.contains("salary|refund|credit|interest", case=False, regex=True)
        data.loc[~data["Transaction Type"].isin(["Debit", "Credit"]), "Transaction Type"] = "Debit"
        data.loc[inferred, "Transaction Type"] = "Credit"
        data["Balance"] = pd.to_numeric(data["Balance"], errors="coerce")
        return data.dropna(subset=["Date", "Description", "Amount"]).reset_index(drop=True)

    @staticmethod
    def normalize_text(value: str) -> str:
        return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", str(value).lower())).strip()
