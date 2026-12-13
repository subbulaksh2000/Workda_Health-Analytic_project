# Task 1 · Healthcare Data Cleaning & Understanding

Clean and validate synthetic hospital admission records from three hospital sites. The workflow retains one stay per PatientID and documents how duplicate rows, inconsistent formats, missing values and out-of-range measurements were handled.

| File | Purpose |
| --- | --- |
| [patients_admissions_raw.csv](patients_admissions_raw.csv) | Original Workora input with 1,220 rows |
| [patients_clean.csv](patients_clean.csv) | Validated output with 1,200 unique stays |
| [clean_patients.py](clean_patients.py) | Reproducible cleaning script |
| [cleaning_log.pdf](cleaning_log.pdf) | Cleaning decisions, audit counts and descriptive statistics |

From this folder, run:

```bash
python -m pip install pandas
python clean_patients.py patients_admissions_raw.csv patients_clean_regenerated.csv
```

The script removes 14 exact copies and six later conflicting rows. It converts date formats, splits blood pressure and dosage fields, and leaves unresolved values blank.

**Data source** · Workora Healthcare & Pharmacy Data Analytics Task 1 kit. Synthetic training data.
