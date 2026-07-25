"""Professional PDF, Excel and textual reporting."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from utils import REPORT_DIR, ensure_directories

class ReportGenerator:
    def export_excel(self, data: pd.DataFrame, comparison: pd.DataFrame | None = None) -> Path:
        ensure_directories(); path = REPORT_DIR / "spend_category_report.xlsx"
        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            data.to_excel(writer, sheet_name="Categorized Transactions", index=False)
            if comparison is not None: comparison.to_excel(writer, sheet_name="Model Comparison", index=False)
        return path
    def export_pdf(self, data: pd.DataFrame, insights: dict, comparison: pd.DataFrame | None, chart_paths: dict) -> Path:
        ensure_directories(); path = REPORT_DIR / "spend_category_report.pdf"; styles = getSampleStyleSheet(); story = []
        story += [Paragraph("Spend Category Auto-Classifier", styles["Title"]), Paragraph("Personal Finance Intelligence Report", styles["Heading2"]), Spacer(1, 12)]
        story += [Paragraph(f"Highest spending category: <b>{insights['highest_category']}</b> ({insights['highest_amount']:,.2f})", styles["BodyText"]), Paragraph(insights["recommendation"], styles["BodyText"]), Paragraph(f"Unusual transactions detected: {len(insights['unusual'])}", styles["BodyText"]), Spacer(1, 12)]
        if comparison is not None:
            table_data = [[str(x) for x in comparison.columns]] + [[f"{v:.3f}" if isinstance(v, float) else str(v) for v in row] for row in comparison.itertuples(index=False, name=None)]
            table = Table(table_data, repeatRows=1); table.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,0), colors.HexColor("#263238")), ("TEXTCOLOR", (0,0),(-1,0), colors.white), ("GRID", (0,0),(-1,-1), .25, colors.grey), ("FONTSIZE", (0,0),(-1,-1), 7), ("ROWBACKGROUNDS", (0,1),(-1,-1), [colors.whitesmoke, colors.lightgrey])]))
            story += [Paragraph("Model Evaluation", styles["Heading2"]), table, Spacer(1, 14)]
        for name in ["category_distribution.png", "spending_by_category.png", "monthly_trend.png", "model_comparison.png"]:
            if name in chart_paths:
                story += [Image(str(chart_paths[name]), width=6.4*inch, height=3.7*inch), Spacer(1, 10)]
        SimpleDocTemplate(str(path), pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36).build(story)
        return path
