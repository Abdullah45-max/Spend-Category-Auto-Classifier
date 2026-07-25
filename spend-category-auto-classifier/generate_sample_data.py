"""Create a reproducible, labelled bank statement for demonstrations and tests."""
from __future__ import annotations
import csv
import shutil
from datetime import date, timedelta
from pathlib import Path
from utils import DATA_DIR, ensure_directories

TEMPLATES = {
    "Food & Dining": [("KFC Restaurant", 1200), ("McDonalds", 850), ("Local Cafe", 650)],
    "Grocery": [("Carrefour Grocery", 5400), ("Fresh Mart", 2800), ("Metro Cash Carry", 4300)],
    "Fuel": [("Shell Petrol Station", 6000), ("PSO Fuel", 4800), ("Total Parco", 5200)],
    "Transport": [("Uber Trip", 550), ("Careem Ride", 700), ("Metro Ticket", 80)],
    "Shopping": [("Nike Store", 8500), ("Zara Outlet", 7200), ("Sapphire Store", 3600)],
    "Medical": [("City Pharmacy", 2300), ("Aga Khan Lab", 4200), ("Health Clinic", 3500)],
    "Utilities": [("K Electric Utility", 7800), ("Sui Gas Bill", 2100), ("Water Board", 900)],
    "Education": [("Coursera Course", 2500), ("University Fee", 18000), ("Book Shop", 1600)],
    "Entertainment": [("Netflix Subscription", 700), ("Cinema Ticket", 1100), ("Spotify Premium", 350)],
    "Salary": [("Employer Salary Credit", 120000), ("Monthly Payroll", 110000), ("Salary Deposit", 125000)],
    "Investment": [("Mutual Fund Investment", 15000), ("Stock Broker", 20000), ("ETF Purchase", 10000)],
    "Transfer": [("Bank Transfer to Ali", 5000), ("IBFT Transfer", 8500), ("Wallet Transfer", 2200)],
    "ATM Withdrawal": [("ATM Cash Withdrawal", 10000), ("ATM Withdrawal", 5000), ("Cash Machine", 8000)],
    "Online Shopping": [("Daraz Online Order", 3200), ("Amazon Marketplace", 6500), ("Foodpanda Order", 1200)],
    "Bills": [("PTCL Internet Bill", 2800), ("Mobile Postpaid Bill", 1800), ("Cable TV Bill", 1500)],
    "Rent": [("Apartment Rent", 45000), ("House Rent Payment", 50000), ("Office Rent", 30000)],
    "Insurance": [("Jubilee Insurance", 6500), ("EFU Premium", 4200), ("Life Insurance", 5000)],
    "Travel": [("PIA Flight Booking", 35000), ("Hotel Reservation", 18000), ("Train Ticket", 3000)],
    "Others": [("Miscellaneous Purchase", 1200), ("Service Charge", 300), ("Unknown Merchant", 950)],
}

def generate() -> None:
    ensure_directories(); rows=[]; balance=250000.; start=date(2025, 1, 2); n=0
    for category, entries in TEMPLATES.items():
        for repeat in range(8):
            description, base=entries[repeat % len(entries)]; amount=base + (repeat * 37)
            transaction_type="Credit" if category == "Salary" else "Debit"; balance += amount if transaction_type == "Credit" else -amount
            rows.append([start+timedelta(days=n*2), description, amount, transaction_type, round(balance,2), category]); n+=1
    with (DATA_DIR / "sample_bank_statement.csv").open("w", newline="", encoding="utf-8") as f:
        writer=csv.writer(f); writer.writerow(["Date","Description","Amount","Transaction Type","Balance","Category"]); writer.writerows(rows)
    shutil.copyfile(DATA_DIR / "sample_bank_statement.csv", DATA_DIR / "clean_bank_statement.csv")
    frequencies = {}
    for row in rows: frequencies[row[1].lower()] = frequencies.get(row[1].lower(), 0) + 1
    with (DATA_DIR / "engineered_features.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Description", "Amount", "Transaction Type", "Balance", "Category", "Text", "DayOfWeek", "Month", "TransactionFrequency"])
        for row in rows:
            dt, description = row[0], row[1]
            writer.writerow(row + [description.lower(), dt.weekday(), dt.month, frequencies[description.lower()]])
    # A root-level copy is convenient for first-time users and mirrors the documented layout.
    shutil.copyfile(DATA_DIR / "sample_bank_statement.csv", Path(__file__).with_name("sample_bank_statement.csv"))

if __name__ == "__main__": generate()
