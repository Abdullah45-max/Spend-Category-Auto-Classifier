"""Dark themed PyQt5 desktop application."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget, QComboBox, QTextEdit
from classifier import SpendCategoryClassifier
from preprocessing import BankStatementPreprocessor
from dashboard import FinanceInsights
from report_generator import ReportGenerator
from utils import MODEL_DIR, REPORT_DIR

class SpendClassifierWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle("Spend Category Auto-Classifier"); self.resize(1200, 760)
        self.data = pd.DataFrame(); self.model = SpendCategoryClassifier(); self.preprocessor = BankStatementPreprocessor(); self.setStyleSheet("QMainWindow,QWidget{background:#171b22;color:#e7edf3;} QPushButton{background:#1f9d8b;color:white;padding:8px;border-radius:4px;} QLineEdit,QComboBox,QTextEdit,QTableWidget{background:#232a34;color:#e7edf3;border:1px solid #3a4654;} QTabBar::tab{background:#232a34;color:#e7edf3;padding:10px 18px;} QTabBar::tab:selected{background:#1f9d8b;}")
        tabs = QTabWidget(); self.setCentralWidget(tabs)
        tabs.addTab(self._home(), "Home"); tabs.addTab(self._upload(), "Upload Data"); self.table = QTableWidget(); tabs.addTab(self._transactions(), "Transactions"); tabs.addTab(self._predictions(), "Category Predictions"); tabs.addTab(self._analytics(), "Analytics Dashboard"); tabs.addTab(self._evaluation(), "Model Evaluation"); tabs.addTab(self._reports(), "Reports")
    def _page(self, title):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel(f"<h2>{title}</h2>")); return w,l
    def _home(self):
        w,l=self._page("Spend Category Auto-Classifier"); l.addWidget(QLabel("Import a statement, classify transactions with the trained ML model, and export actionable finance insights.")); l.addStretch(); return w
    def _upload(self):
        w,l=self._page("Upload CSV or Excel Bank Statement"); b=QPushButton("Choose Statement File"); b.clicked.connect(self.upload); l.addWidget(b); self.upload_status=QLabel("No file loaded."); l.addWidget(self.upload_status); l.addStretch(); return w
    def _transactions(self):
        w,l=self._page("Transactions"); row=QHBoxLayout(); self.search=QLineEdit(); self.search.setPlaceholderText("Search description..."); self.search.textChanged.connect(self.refresh_table); self.filter=QComboBox(); self.filter.addItem("All Categories"); self.filter.currentTextChanged.connect(self.refresh_table); row.addWidget(self.search); row.addWidget(self.filter); l.addLayout(row); l.addWidget(self.table); return w
    def _predictions(self):
        w,l=self._page("Category Predictions"); b=QPushButton("Predict Categories"); b.clicked.connect(self.predict); l.addWidget(b); self.pred_status=QLabel("Load a statement first."); l.addWidget(self.pred_status); l.addStretch(); return w
    def _analytics(self):
        w,l=self._page("AI Insights"); self.insights_box=QTextEdit(); self.insights_box.setReadOnly(True); l.addWidget(self.insights_box); return w
    def _evaluation(self):
        w,l=self._page("Model Evaluation"); self.eval_box=QTextEdit(); self.eval_box.setReadOnly(True); l.addWidget(self.eval_box); return w
    def _reports(self):
        w,l=self._page("Reports & Export"); b=QPushButton("Export Categorized CSV, Excel and PDF"); b.clicked.connect(self.export); l.addWidget(b); self.report_status=QLabel("Reports will be saved in reports/."); l.addWidget(self.report_status); l.addStretch(); return w
    def upload(self):
        path,_=QFileDialog.getOpenFileName(self,"Select statement", "", "Statements (*.csv *.xlsx *.xls)")
        if path:
            try: self.data=self.preprocessor.load(path); self.upload_status.setText(f"Loaded {len(self.data)} transactions."); self.refresh_table()
            except Exception as e: QMessageBox.critical(self,"Import error",str(e))
    def predict(self):
        if self.data.empty: return
        try:
            self.model.load(MODEL_DIR / "best_spend_category_model.pkl"); self.data=self.model.predict(self.data); self.filter.clear(); self.filter.addItem("All Categories"); self.filter.addItems(sorted(self.data["Predicted Category"].unique())); self.pred_status.setText("Predictions complete."); self.refresh_table(); self.show_insights()
        except Exception as e: QMessageBox.critical(self,"Prediction error",str(e))
    def refresh_table(self):
        if self.data.empty: return
        view=self.data.copy(); needle=self.search.text().lower() if hasattr(self,"search") else ""; selected=self.filter.currentText() if hasattr(self,"filter") else "All Categories"
        if needle: view=view[view["Description"].str.lower().str.contains(needle,na=False)]
        if selected != "All Categories" and "Predicted Category" in view: view=view[view["Predicted Category"]==selected]
        self.table.setColumnCount(len(view.columns)); self.table.setHorizontalHeaderLabels(list(view.columns)); self.table.setRowCount(len(view))
        for i,row in enumerate(view.astype(str).itertuples(index=False, name=None)):
            for j,value in enumerate(row): self.table.setItem(i,j,QTableWidgetItem(value))
        self.table.resizeColumnsToContents()
    def show_insights(self):
        info=FinanceInsights.generate(self.data); monthly="\n".join(f"{k}: {v:,.2f}" for k,v in info["monthly"].items())
        self.insights_box.setText(f"Highest spending: {info['highest_category']} ({info['highest_amount']:,.2f})\n\nMonthly spending:\n{monthly}\n\nUnusual transactions: {len(info['unusual'])}\n\nRecommendation: {info['recommendation']}")
    def export(self):
        if self.data.empty: return
        self.data.to_csv(REPORT_DIR / "categorized_transactions.csv", index=False); ReportGenerator().export_excel(self.data); self.report_status.setText(f"Exported results to {REPORT_DIR}")

def run_app():
    app=QApplication([]); window=SpendClassifierWindow(); window.show(); app.exec_()
