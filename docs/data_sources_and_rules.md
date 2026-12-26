# Data Sources & Quality Rules

## Data Sources

* **Primary Dataset:** `Crime_Data_from_2020_to_Present.csv` (955,339 raw rows; excluded from GitHub due to file size).

* **Geographic Lookup (JSON):** `data/area_lookup.json` (maps `area_code` across 21 areas to `area_name` and `region_name` via left join).

* **Severity Policy Lookup (CSV):** `data/severity_policy.csv` (maps `severity_flag` to `priority_level` and `sla_hours` via left join).

* **Processing Environment:** PySpark on Google Colab (aligned conceptually with S3 / Glue without incurring cloud billing).

## Data Quality Rules (8 Rules)

1. **R1 — Crime ID:** Non-null, non-empty, and unique (`DR_NO` → `crime_id`).

2. **R2 — Date:** Valid non-null `crime_date` parsed from raw date strings.

3. **R3 — Crime Type:** Non-null, non-empty `crime_type`.

4. **R4 — City / Area:** Non-null, non-empty `city`.

5. **R5 — Coordinates:** Non-null, non-zero `latitude` (-90..90) and `longitude` (-180..180).

6. **R6 — Duplicate Records:** Detect and isolate duplicate records by full key (`crime_id`, `crime_date`, `city`, `crime_type`).

7. **R7 — Date Range:** `crime_date` between `2020-01-01` and current date.

8. **R8 — Victims Count:** Non-null and non-negative (`victims_count >= 0`).

## Latest Run Summary & Outputs

* **Raw rows:** 955,339

* **Clean rows:** 952,951 (`crime_clean.parquet`, including `year_month`, `severity_flag`, `priority_level`, and `sla_hours`)

* **Rejected rows:** 2,388 (`bad_rows.parquet`, including `reject_reason`)

* **Handoff bundle:** `clean_outputs.zip` (shared with teammate for curated modeling; excluded from GitHub)

* **Execution proof:** `docs/screenshots/colab_run_v2.jpg`
