"""Shared constants and file utilities."""
from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR, MODEL_DIR, REPORT_DIR = (ROOT / "data", ROOT / "models", ROOT / "reports")
CATEGORIES = ["Food & Dining", "Grocery", "Fuel", "Transport", "Shopping", "Medical", "Utilities", "Education", "Entertainment", "Salary", "Investment", "Transfer", "ATM Withdrawal", "Online Shopping", "Bills", "Rent", "Insurance", "Travel", "Others"]
REQUIRED_COLUMNS = ["Date", "Description", "Amount", "Transaction Type", "Balance"]

def ensure_directories() -> None:
    for directory in (DATA_DIR, MODEL_DIR, REPORT_DIR):
        directory.mkdir(parents=True, exist_ok=True)
