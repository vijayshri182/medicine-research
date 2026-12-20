# Data Quality Report (aggregate)

- Data root: `C:\Vijay_GitHub\medicine-research\novartis-breastcancer`
- Split: `train`

## Baseline
- Rows: 1146
- Columns: 295
- Patients: 1146
- Duplicate IDs: 0
- STUDYTYPE counts: {'2': 1146}
- PROGRESS counts: {'0': 540, '1': 606}
- PROGRESSDAY range: 100.0 – 2515.0 (mean 922.08)
- Columns with any missing: 204
- All-zero/all-blank columns: 60

## Longitudinal tables
### ECG
- Rows: 2324; patients: 930
- Columns with missing: 7
- Referential integrity: baseline=1146, table=930, table_not_in_baseline=0, baseline_missing_from_table=216

### ECOG
- Rows: 4311; patients: 1041
- Columns with missing: 0
- Referential integrity: baseline=1146, table=1041, table_not_in_baseline=0, baseline_missing_from_table=105

### PriorMED
- Rows: 1180; patients: 622
- Columns with missing: 5
- Referential integrity: baseline=1146, table=622, table_not_in_baseline=0, baseline_missing_from_table=524

### PriorRAD
- Rows: 738; patients: 600
- Columns with missing: 3
- Referential integrity: baseline=1146, table=600, table_not_in_baseline=0, baseline_missing_from_table=546

### PriorSUR
- Rows: 909; patients: 725
- Columns with missing: 2
- Referential integrity: baseline=1146, table=725, table_not_in_baseline=0, baseline_missing_from_table=421

### QS1
- Rows: 1336; patients: 889
- Columns with missing: 2
- Referential integrity: baseline=1146, table=889, table_not_in_baseline=0, baseline_missing_from_table=257

### QS2
- Rows: 1335; patients: 887
- Columns with missing: 2
- Referential integrity: baseline=1146, table=887, table_not_in_baseline=0, baseline_missing_from_table=259

### VS
- Rows: 4632; patients: 1120
- Columns with missing: 5
- Referential integrity: baseline=1146, table=1120, table_not_in_baseline=0, baseline_missing_from_table=26


---

# Test split (placeholder, 6 rows)
- Data root: `C:\Vijay_GitHub\medicine-research\novartis-breastcancer`
- Split: `test`

## Baseline
- Rows: 6
- Columns: 293
- Patients: 6
- Duplicate IDs: 0
- STUDYTYPE counts: {'1': 3, '2': 3}
- Columns with any missing: 203
- All-zero/all-blank columns: 254

## Longitudinal tables
### ECG
- Rows: 6; patients: 5
- Columns with missing: 2
- Referential integrity: baseline=6, table=5, table_not_in_baseline=0, baseline_missing_from_table=1

### ECOG
- Rows: 7; patients: 5
- Columns with missing: 0
- Referential integrity: baseline=6, table=5, table_not_in_baseline=0, baseline_missing_from_table=1

### PriorMED
- Rows: 4; patients: 4
- Columns with missing: 3
- Referential integrity: baseline=6, table=4, table_not_in_baseline=0, baseline_missing_from_table=2

### PriorRAD
- Rows: 3; patients: 3
- Columns with missing: 0
- Referential integrity: baseline=6, table=3, table_not_in_baseline=0, baseline_missing_from_table=3

### PriorSUR
- Rows: 4; patients: 4
- Columns with missing: 0
- Referential integrity: baseline=6, table=4, table_not_in_baseline=0, baseline_missing_from_table=2

### QS1
- Rows: 6; patients: 4
- Columns with missing: 0
- Referential integrity: baseline=6, table=4, table_not_in_baseline=0, baseline_missing_from_table=2

### QS2
- Rows: 6; patients: 4
- Columns with missing: 0
- Referential integrity: baseline=6, table=4, table_not_in_baseline=0, baseline_missing_from_table=2

### VS
- Rows: 8; patients: 6
- Columns with missing: 0
- Referential integrity: baseline=6, table=6, table_not_in_baseline=0, baseline_missing_from_table=0
