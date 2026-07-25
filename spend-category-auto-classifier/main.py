"""Project entry point: build artifacts or launch the desktop application."""
from __future__ import annotations
import argparse
from pathlib import Path
import json
from classifier import SpendCategoryClassifier
from preprocessing import BankStatementPreprocessor
from visualization import Visualizer
from dashboard import FinanceInsights
from report_generator import ReportGenerator
from utils import DATA_DIR, REPORT_DIR, ensure_directories

def build_artifacts() -> None:
    ensure_directories()
    if not (DATA_DIR / "sample_bank_statement.csv").exists():
        from generate_sample_data import generate
        generate()
    raw = BankStatementPreprocessor().load(str(DATA_DIR / "sample_bank_statement.csv"))
    labelled = raw[raw["Category"].notna()].copy(); clf = SpendCategoryClassifier(); result = clf.train(labelled); clf.save()
    predicted = clf.predict(raw); predicted.to_csv(DATA_DIR / "categorized_sample.csv", index=False)
    engineered = clf.engineer.transform(raw); engineered.to_csv(DATA_DIR / "engineered_features.csv", index=False)
    charts = Visualizer().save_all(predicted, result.comparison, result.confusion)
    insights = FinanceInsights.generate(predicted); ReportGenerator().export_excel(predicted, result.comparison); ReportGenerator().export_pdf(predicted, insights, result.comparison, charts)
    (REPORT_DIR / "evaluation_report.json").write_text(json.dumps({"best_model": result.best_name, "comparison": result.comparison.to_dict(orient="records"), "classification_report": result.report}, indent=2), encoding="utf-8")
    print(f"Best model: {result.best_name}. Artifacts written to {REPORT_DIR}")

if __name__ == "__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--build", action="store_true", help="Train model and generate reports"); parser.add_argument("--gui", action="store_true", help="Launch PyQt5 GUI"); args=parser.parse_args()
    if args.build: build_artifacts()
    elif args.gui:
        from gui import run_app; run_app()
    else: parser.print_help()
