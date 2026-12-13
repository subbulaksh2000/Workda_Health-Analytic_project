# Task 5 · Healthcare Predictive Analytics

**Subbulakshmi Natarajan · Workora Healthcare & Pharmacy Data Analytics**

Predict 30-day readmission from information available at discharge, using 3,000 synthetic records.

| File | Purpose |
| --- | --- |
| [readmission_training_data.csv](readmission_training_data.csv) | Original synthetic Workora dataset |
| [readmission_analysis.ipynb](readmission_analysis.ipynb) | End-to-end modelling and evaluation |
| [readmission_model_report.pdf](readmission_model_report.pdf) | Model card, evaluation charts, feature importance and fairness |
| [readmission_predictions.csv](readmission_predictions.csv) | Scores and Yes/No predictions for 600 held-out test records |
| [requirements.txt](requirements.txt) | Tested Python package versions |

## Reproduce the analysis

Install dependencies with `python -m pip install -r requirements.txt`. Open the notebook in Jupyter or Colab, keep the dataset in the working directory, and run all cells. The notebook regenerates the PDF and CSV.

## Results

Logistic regression achieved the highest mean five-fold development ROC-AUC (0.716), ahead of the random forest (0.693) and XGBoost (0.687). On the untouched 600-row test set it achieved ROC-AUC of 0.723, average precision of 0.438, precision of 39.0% and recall of 43.4%. The frozen threshold came from development out-of-fold scores and reflects an illustrative flag budget.

The model excludes the post-outcome cost field, patient identifier, discharge date and payment type. Payment type was evaluated separately on development folds and included in the held-out subgroup audit.

**Data source** · Workora Healthcare & Pharmacy Data Analytics Task 5 kit. This synthetic exercise does not yield calibrated clinical risk estimates.
