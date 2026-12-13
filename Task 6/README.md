# Task 6 · Clinical Trial Efficacy Metrics

**Subbulakshmi Natarajan · Workora Healthcare & Pharmacy Data Analytics**

A protocol-based analysis of a fictional 12-week knee osteoarthritis trial. The primary endpoint is the reduction in pain and function score from baseline to week 12.

| File | Purpose |
| --- | --- |
| [clinical_efficacy_report.pdf](clinical_efficacy_report.pdf) | Submission report with participant flow, statistical tests, figures and safety findings |
| [clinical_efficacy_analysis.ipynb](clinical_efficacy_analysis.ipynb) | Reproducible analysis and PDF generation |
| [trial_wkx208_knee_pain.csv](trial_wkx208_knee_pain.csv) | Original synthetic Workora dataset, 420 participants |
| [requirements.txt](requirements.txt) | Tested Python package versions |

Install dependencies with `python -m pip install -r requirements.txt`. Then open the notebook in Jupyter or Colab with the CSV in the working directory and run all cells.

The week-12 observed-case analysis included 371 participants. WKX-208 improved the score by 7.40 points more than placebo (95% CI 5.66–9.13). The all-randomised last-observation-carried-forward analysis gave a similar 7.33-point difference. The fictional protocol provides no minimum clinically important difference.
