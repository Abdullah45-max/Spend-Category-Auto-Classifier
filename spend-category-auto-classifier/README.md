# Spend Category Auto-Classifier

An end-to-end personal-finance ML project that imports bank statements, derives NLP and transaction features, predicts spend categories, compares three models, and presents findings in a dark PyQt5 desktop application.

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py --build
python main.py --gui
```

`--build` creates the supplied synthetic labelled statement automatically when it is absent.

## Input schema

CSV/XLSX files must contain `Date`, `Description`, `Amount`, `Transaction Type`, and `Balance`. `Transaction Type` should be Debit or Credit. The optional `Category` column is used only to train labelled datasets.

## Architecture

`preprocessing.py` validates and cleans statements. `feature_engineering.py` creates TF-IDF text inputs plus amount, debit/credit, calendar, and frequency features. `classifier.py` trains MultinomialNB, linear SVM, and Random Forest pipelines, runs weighted-F1 cross-validation, picks the strongest model, and serializes it with joblib.

`visualization.py` creates PNG and interactive Plotly HTML charts. `dashboard.py` produces deterministic finance insights. `report_generator.py` exports CSV/XLSX/PDF. `gui.py` provides the PyQt5 workflow.

## Generated artifacts

- `models/best_spend_category_model.pkl`
- `data/categorized_sample.csv` and `data/engineered_features.csv`
- `reports/evaluation_report.json`, PNG charts, interactive HTML, Excel and PDF reports

## Notes

The included synthetic sample is deliberately labelled to make the project immediately reproducible. For real deployment, replace it with reviewed historical transactions and periodically retrain. Predictions are decision support, not financial advice.
