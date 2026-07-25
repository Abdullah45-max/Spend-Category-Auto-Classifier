"""Training, evaluation, persistence and prediction for spend categories."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report, precision_recall_fscore_support, confusion_matrix, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MaxAbsScaler, OneHotEncoder
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from feature_engineering import TransactionFeatureEngineer
from utils import CATEGORIES, MODEL_DIR, ensure_directories

@dataclass
class TrainingResult:
    best_name: str
    comparison: pd.DataFrame
    report: dict
    confusion: np.ndarray
    y_test: np.ndarray
    probabilities: np.ndarray | None

class SpendCategoryClassifier:
    def __init__(self) -> None:
        self.engineer = TransactionFeatureEngineer()
        self.model: Pipeline | None = None
        self.model_name = ""

    def _preprocessor(self) -> ColumnTransformer:
        return ColumnTransformer([
            ("text", TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True), "Text"),
            ("numeric", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", MaxAbsScaler())]), self.engineer.numeric_features),
            ("type", OneHotEncoder(handle_unknown="ignore"), self.engineer.categorical_features),
        ])

    def _pipeline(self, estimator) -> Pipeline:
        return Pipeline([("features", self._preprocessor()), ("model", estimator)])

    def train(self, labelled: pd.DataFrame) -> TrainingResult:
        if "Category" not in labelled:
            raise ValueError("Training data requires a Category column.")
        features = self.engineer.transform(labelled)
        x_train, x_test, y_train, y_test = train_test_split(features, labelled["Category"], test_size=.25, random_state=42, stratify=labelled["Category"])
        candidates = {
            "Multinomial Naive Bayes": MultinomialNB(alpha=.25),
            "Support Vector Machine": SVC(C=2.0, kernel="linear", probability=True, random_state=42),
            "Random Forest": RandomForestClassifier(n_estimators=250, max_features="sqrt", n_jobs=-1, random_state=42),
        }
        rows, fitted = [], {}
        cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
        for name, estimator in candidates.items():
            pipe = self._pipeline(estimator)
            scores = cross_val_score(pipe, x_train, y_train, cv=cv, scoring="f1_weighted", n_jobs=1)
            pipe.fit(x_train, y_train)
            pred = pipe.predict(x_test)
            rows.append({"Model": name, "Accuracy": accuracy_score(y_test, pred), "Precision": precision_recall_fscore_support(y_test, pred, average="weighted", zero_division=0)[0], "Recall": precision_recall_fscore_support(y_test, pred, average="weighted", zero_division=0)[1], "F1 Score": precision_recall_fscore_support(y_test, pred, average="weighted", zero_division=0)[2], "CV F1 Mean": scores.mean(), "CV F1 Std": scores.std()})
            fitted[name] = pipe
        comparison = pd.DataFrame(rows).sort_values(["CV F1 Mean", "F1 Score"], ascending=False).reset_index(drop=True)
        self.model_name = comparison.iloc[0]["Model"]
        self.model = fitted[self.model_name]
        best_pred = self.model.predict(x_test)
        proba = self.model.predict_proba(x_test) if hasattr(self.model, "predict_proba") else None
        report = classification_report(y_test, best_pred, labels=CATEGORIES, output_dict=True, zero_division=0)
        return TrainingResult(self.model_name, comparison, report, confusion_matrix(y_test, best_pred, labels=CATEGORIES), y_test.to_numpy(), proba)

    def predict(self, data: pd.DataFrame) -> pd.DataFrame:
        if self.model is None: raise RuntimeError("No trained model loaded.")
        engineered = self.engineer.transform(data)
        output = data.copy()
        output["Predicted Category"] = self.model.predict(engineered)
        if hasattr(self.model, "predict_proba"):
            output["Confidence"] = self.model.predict_proba(engineered).max(axis=1)
        return output

    def save(self, path: str | Path | None = None) -> Path:
        ensure_directories(); target = Path(path or MODEL_DIR / "best_spend_category_model.pkl")
        joblib.dump({"model": self.model, "model_name": self.model_name}, target); return target

    def load(self, path: str | Path) -> None:
        packed = joblib.load(path); self.model, self.model_name = packed["model"], packed["model_name"]
