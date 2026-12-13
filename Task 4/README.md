# Task 4 · Adverse Drug Reaction Data Analysis

Screen synthetic spontaneous reports for disproportionate drug–reaction reporting and elevated seriousness. The workflow removes 23 duplicates and analyses 2,601 reports.

| File | Purpose |
| --- | --- |
| [adr_reports_jan2025_oct2026.csv](adr_reports_jan2025_oct2026.csv) | Original Workora input with 2,624 reports |
| [adr_analysis.ipynb](adr_analysis.ipynb) | Reproducible screening, age analysis and label review |
| [adr_analysis_report.pdf](adr_analysis_report.pdf) | Findings, methods, age chart and prescribing-label references |

Open the notebook in Jupyter or Colab. Keep the CSV in the notebook working directory and run all cells. Install `pandas`, `numpy`, `matplotlib` and `reportlab` if needed. The notebook regenerates the PDF and exports `adr_pair_metrics.csv` and `adr_label_review.csv`.

**Data source** · Workora Healthcare & Pharmacy Data Analytics Task 4 kit. Reports and Daprexa are fictional. Reporting proportions describe this training dataset and cannot establish clinical incidence or causation.
