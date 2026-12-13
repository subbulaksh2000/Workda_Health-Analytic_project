# Task 7 · Pharmacy Inventory Optimization

**Subbulakshmi Natarajan · Workora Healthcare & Pharmacy Data Analytics**

Replenishment analysis for 40 synthetic pharmacy SKUs using 183 days of dispensing from June through November 2026.

| File | Purpose |
| --- | --- |
| [inventory_optimization_report.pdf](inventory_optimization_report.pdf) | Submission report and all-SKU appendix |
| [inventory_optimization.csv](inventory_optimization.csv) | Safety stock, reorder point, EOQ, stock gap, order decision, and shelf-life check for every SKU |
| [monthly_dispensing.csv](monthly_dispensing.csv) | Recorded monthly dispensing totals for every SKU |
| [inventory_optimization.ipynb](inventory_optimization.ipynb) | Reproducible calculations and report generation |
| [sku_master.csv](sku_master.csv) | Original Workora SKU data, including costs, stock, service targets and lead times |
| [dispensing_jun_nov2026.csv](dispensing_jun_nov2026.csv) | Original Workora daily dispensing and stockout flags |
| [requirements.txt](requirements.txt) | Tested dependencies |

Install dependencies with `python -m pip install -r requirements.txt`. Keep the source CSVs in the notebook working directory and run all cells.

Six of 40 items were at or below their reorder points, including three critical items. Demand estimates exclude flagged stockout observations. All order quantities, safety stock and reorder points are rounded up. The data and recommendations are fictional.
