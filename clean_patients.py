"""Clean the Workora synthetic admissions CSV. Requires Python 3 and pandas."""
import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd

CODES = dict(zip(
    'E11 I10 I50 J44 J45 J18 N18 I63'.split(),
    ['Type 2 Diabetes', 'Hypertension', 'Heart Failure', 'COPD', 'Asthma',
     'Pneumonia', 'Chronic Kidney Disease', 'Stroke'],
))
RANGES = {
    'Age': (18, 100), 'HeartRate': (35, 180), 'WeightKg': (30, 200),
    'HeightCm': (130, 210), 'HbA1c': (4, 18), 'ComorbidityCount': (0, 10),
    'PriorAdmissions12M': (0, 12), 'LengthOfStayDays': (0, 60),
}
DOSES = {
    'Metformin': ('mg', 500, 1000), 'Glimepiride': ('mg', 1, 8),
    'Insulin glargine': ('units', 2, 80), 'Amlodipine': ('mg', 2.5, 10),
    'Telmisartan': ('mg', 20, 80), 'Furosemide': ('mg', 20, 80),
    'Bisoprolol': ('mg', 1.25, 10), 'Tiotropium': ('mcg', 2.5, 18),
    'Budesonide': ('mcg', 100, 800), 'Salbutamol': ('mcg', 100, 200),
    'Amoxicillin-clavulanate': ('mg', 375, 1000), 'Ceftriaxone': ('mg', 1000, 2000),
    'Sevelamer': ('mg', 800, 1600), 'Aspirin': ('mg', 75, 325),
    'Atorvastatin': ('mg', 10, 80), 'Clopidogrel': ('mg', 75, 600),
}
CATEGORIES = {
    'Sex': ['Female', 'Male'], 'HospitalSite': ['Pune', 'Nagpur', 'Nashik'],
    'PrimaryMedication': list(DOSES), 'ICD10': list(CODES),
    'TreatmentOutcome': ['Improved', 'Stable', 'Worsened'],
    'DischargeDisposition': ['Home', 'Home care', 'Rehabilitation', 'Transferred', 'Died'],
    'FollowUpBooked': ['Yes', 'No'], 'Readmitted30Days': ['Yes', 'No'],
}
DATES = ['DateOfBirth', 'AdmissionDate', 'DischargeDate']
INTEGER = set(RANGES) - {'WeightKg', 'HbA1c'}


def parse_dob(value):
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d %b %Y'):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return pd.NaT


def clean(df, conflicts=()):
    data = df.copy()
    counts = {}
    notes = {idx: [] for idx in data.index}

    def record(mask, label, reason, flag=True):
        hit = mask.fillna(False)
        counts[label] = (int(hit.sum()), reason)
        if flag:
            for idx in hit[hit].index:
                notes[idx].append(label)

    for col in df:
        empty = df[col].str.strip().eq('')
        if col == 'HbA1c':
            diabetes = df.ICD10.str.strip().str.upper().eq('E11')
            record(empty & ~diabetes, 'HbA1c expected blank', 'Outside the diabetes subset.', False)
            empty &= diabetes
        if empty.any():
            record(empty, f'{col} missing', 'Source value absent. Leave blank unless recoverable from dates.')

    record(df.PatientID.isin(conflicts), 'Conflicting PatientID',
           'Retain the first source row under the kit rule. The alternate value remains unresolved.')
    for col, choices in CATEGORIES.items():
        mapping = {value.lower(): value for value in choices}
        if col == 'Sex':
            mapping.update(f='Female', m='Male')
        if col in ('FollowUpBooked', 'Readmitted30Days'):
            mapping.update(y='Yes', n='No')
        key = data[col].str.strip().str.lower()
        tidy = key.map(mapping)
        record(tidy.notna() & tidy.ne(df[col]), f'{col} standardised', 'Map spelling, case or whitespace to the dictionary.', False)
        record(tidy.isna() & key.ne(''), f'{col} unknown', 'Blank unrecognised or Unknown categories.')
        data[col] = tidy
    named = data.ICD10.map(CODES)
    record(named.notna() & named.ne(df.Diagnosis), 'Diagnosis standardised', 'Use the verified ICD10 category name.', False)
    data['Diagnosis'] = named

    for col in DATES:
        source = df[col].str.strip()
        parsed = source.map(parse_dob) if col == 'DateOfBirth' else pd.to_datetime(source, format='%Y-%m-%d', errors='coerce')
        record(source.ne('') & parsed.isna(), f'{col} invalid date', 'Blank dates that cannot be parsed.')
        record(parsed.notna() & parsed.dt.strftime('%Y-%m-%d').ne(df[col]), f'{col} format',
               'Write dates as YYYY-MM-DD. Slash dates use day/month/year.', False)
        data[col] = parsed
    stay_dates = DATES[1:]
    reversed_dates = data.DischargeDate.lt(data.AdmissionDate)
    record(reversed_dates, 'Admission and discharge reversed', 'Swap the date pair as directed by the kit.')
    data.loc[reversed_dates, stay_dates] = data.loc[reversed_dates, stay_dates[::-1]].to_numpy()
    admitted = data.AdmissionDate
    bad_admission = admitted.notna() & ~admitted.between('2025-01-06', '2026-06-30')
    record(bad_admission, 'AdmissionDate outside kit dates', 'Blank admission dates outside the sample window.')
    admitted = data['AdmissionDate'] = admitted.mask(bad_admission)
    dob = data.DateOfBirth
    birthday_pending = (admitted.dt.month * 100 + admitted.dt.day).lt(dob.dt.month * 100 + dob.dt.day)
    derived_age = admitted.dt.year - dob.dt.year - birthday_pending.astype(int)
    bad_dob = derived_age.notna() & ~derived_age.between(*RANGES['Age'])
    record(bad_dob, 'DateOfBirth incompatible with admission', 'Blank DOB if the implied age is outside 18–100.')
    data['DateOfBirth'] = dob.mask(bad_dob)
    derived_age = derived_age.mask(bad_dob)

    for col, bounds in RANGES.items():
        num = pd.to_numeric(df[col], errors='coerce')
        record(df[col].str.strip().ne('') & num.isna(), f'{col} invalid numeric text', 'Blank values that cannot be parsed.')
        record(num.notna() & ~num.between(*bounds), f'{col} raw outside bounds', 'Screen the raw field against dictionary limits before interpreting units or dates.', False)
        if col == 'Age':
            record(derived_age.notna() & derived_age.ne(num), 'Age recalculated', 'Use completed years at admission from valid dates.')
            record(derived_age.isna() & num.between(*bounds), 'Recorded age retained', 'Valid recorded age used when DOB-based age cannot be verified.')
            num = derived_age.fillna(num)
        elif col == 'LengthOfStayDays':
            days = (data.DischargeDate - admitted).dt.days
            record(days.notna() & days.ne(num), 'LengthOfStayDays recalculated', 'Use discharge date minus admission date.')
            num = days
        elif col == 'HeightCm':
            metres = num.between(1.30, 2.10)
            record(metres, 'Height converted from metres', 'Multiply by 100 to produce centimetres.', False)
            num = num.mask(metres, (num * 100).round())
        elif col == 'HbA1c':
            unexpected = data.ICD10.ne('E11') & num.notna()
            record(unexpected, 'HbA1c outside diabetes subset', 'Blank under the kit measurement convention.')
            num = num.mask(unexpected)
            mmol = num.between(20, 130)
            record(mmol, 'HbA1c converted from mmol/mol', 'Divide by 10.929, add 2.15 and round to one decimal.', False)
            num = num.mask(mmol, (num / 10.929 + 2.15).round(1))
        invalid = num.notna() & ~num.between(*bounds)
        if col in INTEGER:
            invalid |= num.notna() & num.mod(1).ne(0)
        record(invalid, f'{col} invalid after conversion', 'Blank values that still fail range or integer rules.')
        data[col] = num.mask(invalid).astype('Int64' if col in INTEGER else 'float64')

    bp = df.BloodPressure.str.lower().str.extract(r'^\s*(\d+)\s*/\s*(\d+)\s*(?:mmhg)?\s*$').astype(float)
    systolic, diastolic = bp[0], bp[1]
    record(systolic.notna(), 'BloodPressure split', 'Extract two integers in mmHg and discard the suffix.', False)
    record(systolic.isna() & df.BloodPressure.str.strip().ne(''), 'BloodPressure invalid text', 'Leave both readings blank.')
    record(systolic.notna() & (~systolic.between(70, 250) | ~diastolic.between(40, 150)),
           'BloodPressure raw outside bounds', 'Screen both raw components before applying the reversal rule.', False)
    swapped = systolic.lt(diastolic) & diastolic.between(70, 250) & systolic.between(40, 150)
    record(swapped, 'BloodPressure reversed', 'Swap the readings when reversal gives an ordered in-range pair.')
    systolic, diastolic = systolic.mask(swapped, diastolic), diastolic.mask(swapped, systolic)
    bad_bp = systolic.notna() & (~systolic.between(70, 250) | ~diastolic.between(40, 150) | systolic.le(diastolic))
    record(bad_bp, 'BloodPressure invalid pair', 'Blank both components when either reading or their order is invalid.')
    data['Systolic'] = systolic.mask(bad_bp).astype('Int64')
    data['Diastolic'] = diastolic.mask(bad_bp).astype('Int64')

    dose = df.Dosage.str.lower().str.extract(r'^\s*(\d+(?:\.\d+)?)\s*(mg|g|mcg|units)\s*$')
    value, unit = dose[0].astype(float), dose[1]
    record(value.notna(), 'Dosage split', 'Extract numeric amount and lowercase unit.', False)
    record(value.isna() & df.Dosage.str.strip().ne(''), 'Dosage invalid text', 'Leave the dose blank and flag for review.')
    expected = data.PrimaryMedication.map({m: spec[0] for m, spec in DOSES.items()})
    grams = unit.eq('g')
    record(grams, 'Dosage converted from g to mg', 'Multiply mass in grams by 1,000.', False)
    value, unit = value.mask(grams, (value * 1000).round(6)), unit.mask(grams, 'mg')
    to_mcg = unit.eq('mg') & expected.eq('mcg')
    to_mg = unit.eq('mcg') & expected.eq('mg')
    record(to_mcg | to_mg, 'Dosage converted to medication unit', 'Convert between mg and mcg using a factor of 1,000.', False)
    value = value.mask(to_mcg, value * 1000).mask(to_mg, value / 1000)
    unit = unit.mask(to_mcg, 'mcg').mask(to_mg, 'mg')
    low = data.PrimaryMedication.map({m: spec[1] for m, spec in DOSES.items()})
    high = data.PrimaryMedication.map({m: spec[2] for m, spec in DOSES.items()})
    invalid_unit = value.notna() & unit.ne(expected)
    invalid_dose = value.notna() & ~invalid_unit & ~value.between(low, high)
    record(invalid_unit, 'Dosage incompatible unit', 'Blank the pair. Insulin units cannot be converted to mass.')
    record(invalid_dose, 'Dosage outside kit range', 'Blank the pair and flag. The correct amount is unknown.')
    data['DoseValue'] = value.mask(invalid_unit | invalid_dose)
    data['DoseUnit'] = unit.mask(invalid_unit | invalid_dose)

    impossible = data.DischargeDisposition.eq('Died') & data.Readmitted30Days.eq('Yes')
    record(impossible, 'Readmission reported after death', 'Blank the conflicting readmission status.')
    data.loc[impossible, 'Readmitted30Days'] = pd.NA
    data['CleaningNote'] = [' | '.join(notes[idx]) for idx in data.index]
    return data.drop(columns=['BloodPressure', 'Dosage']), counts


def process(path):
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    exact = raw.duplicated()
    distinct = raw.loc[~exact]
    alternatives = distinct[distinct.PatientID.duplicated(keep=False)]
    discarded = distinct.PatientID.duplicated()
    retained = distinct.loc[~discarded]
    cleaned, retained_counts = clean(retained, alternatives.PatientID.unique())
    _, raw_counts = clean(raw)
    assert len(raw) == exact.sum() + discarded.sum() + len(cleaned)
    assert cleaned.PatientID.is_unique and cleaned.PatientID.str.fullmatch(r'WKP-\d{5}').all()
    assert cleaned.AdmissionDate.dropna().between('2025-01-06', '2026-06-30').all()
    assert cleaned.DischargeDate.ge(cleaned.AdmissionDate).all()
    assert cleaned.LengthOfStayDays.eq((cleaned.DischargeDate - cleaned.AdmissionDate).dt.days).all()
    assert cleaned.Diagnosis.eq(cleaned.ICD10.map(CODES)).all()
    assert cleaned.loc[cleaned.ICD10.ne('E11'), 'HbA1c'].isna().all()
    for col, bounds in RANGES.items():
        assert cleaned[col].dropna().between(*bounds).all(), col
    has_bp = cleaned.Systolic.notna()
    assert has_bp.equals(cleaned.Diastolic.notna())
    assert cleaned.loc[has_bp, 'Systolic'].between(70, 250).all()
    assert cleaned.loc[has_bp, 'Diastolic'].between(40, 150).all()
    assert cleaned.loc[has_bp, 'Systolic'].gt(cleaned.loc[has_bp, 'Diastolic']).all()
    assert cleaned.DoseValue.notna().equals(cleaned.DoseUnit.notna())
    for med, (unit, low, high) in DOSES.items():
        given = cleaned.loc[cleaned.PrimaryMedication.eq(med) & cleaned.DoseValue.notna()]
        assert given.DoseUnit.eq(unit).all() and given.DoseValue.between(low, high).all()
    return cleaned, raw_counts, retained_counts, exact, discarded, alternatives


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw_csv', type=Path)
    parser.add_argument('clean_csv', type=Path, nargs='?', default=Path('patients_clean.csv'))
    args = parser.parse_args()
    if args.raw_csv.resolve() == args.clean_csv.resolve() or (args.clean_csv.exists() and args.raw_csv.samefile(args.clean_csv)):
        parser.error('Choose a new path for the cleaned CSV.')
    cleaned, raw_counts, counts, exact, discarded, _ = process(args.raw_csv)
    cleaned.to_csv(args.clean_csv, index=False, date_format='%Y-%m-%d')
    print(f'{len(cleaned)} stays saved. Removed {exact.sum()} exact copies and {discarded.sum()} conflicting repeats.')
    print('Cleaning profile (raw rows / retained rows)')
    for name in dict.fromkeys([*raw_counts, *counts]):
        before, after = raw_counts.get(name, (0, ''))[0], counts.get(name, (0, ''))[0]
        if before or after:
            print(f'{name}: {before} / {after}')
    print(cleaned[list(RANGES) + ['Systolic', 'Diastolic']].describe().round(2).to_string())
    for col in [*CATEGORIES, 'Diagnosis']:
        print(col, cleaned[col].fillna('(blank)').value_counts().to_dict())


if __name__ == '__main__':
    main()
