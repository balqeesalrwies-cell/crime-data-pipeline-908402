# Crime Analysis and Data Pipeline using Python, MongoDB, and Power BI

## Overview
This project takes an open crime dataset for Los Angeles (LAPD), cleans it with PySpark (run on Google Colab), stores it in MongoDB Atlas, analyzes it with aggregation pipelines, and presents the results in a Power BI dashboard.

**Pipeline:** Raw data → Cleaning → MongoDB Atlas → Aggregation → Power BI

## Dataset
- 952,951 clean records (2,388 rows rejected for invalid coordinates or victim age)
- Period: January 2020 to June 2024 (2024 is incomplete)
- 21 LAPD areas, 8 regions, 139 crime types

| Column | Description |
|---|---|
| `crime_id` | Report identifier |
| `crime_date`, `year_month` | Date and month of the crime |
| `TIME_OCC`, `occ_hour` | Time and hour of the crime |
| `city` | LAPD area name |
| `region_name` | Region grouping several areas |
| `crime_type` | Crime description |
| `latitude`, `longitude` | Location |
| `victim_age` | Victim age (0 most likely means unknown) |
| `severity_flag`, `priority_level`, `sla_hours` | Derived classification fields |

## Project Structure
```
CrimeAnalysisProject/
├── dashboard/   Power BI file (.pbix)
├── data/        Lookup files (area_lookup.json, severity_policy.csv)
├── docs/        Data sources, quality rules and screenshots
├── glue_jobs/   PySpark cleaning job (clean_job.py)
├── results/     Query results, created when the scripts run
├── scripts/     Upload, query and export scripts
└── README.md
```

## How to Run
1. Install the requirements:
   ```bash
   pip install pandas pymongo pyarrow
   ```
2. Set your MongoDB connection string as an environment variable (PowerShell):
   ```powershell
   $env:MONGO_URI="your_connection_string"
   ```
   The scripts must read it with `os.environ["MONGO_URI"]`.
3. Put the cleaned `crime_clean.parquet` in `data/`, upload it, then run the queries:
   ```bash
   python scripts/upload_to_mongo.py
   python scripts/export_all_queries.py
   ```
4. Open the `.pbix` file in Power BI Desktop and update the data source path.

## Data Quality
The cleaning job applies 8 quality rules. Details are in `docs/data_sources_and_rules.md`.

## Dashboard
- **Page 1, Overview:** total crimes, number of areas, number of crime types, and a crime map.
- **Page 2, Patterns and Trends:** top 10 crime types, crimes by area, by hour, and by month.
- **Page 3, Comparison:** monthly comparison between years and top 10 areas.

## Notes and Limitations
- The sharp drop in 2024 probably reflects incomplete data and should not be read as a decrease in crime.
- The peak at 12:00 may be caused by unknown times being recorded as noon.
- Population data is not part of the dataset.

## Team
| Member | Role |
|---|---|
| Balqees Alrwies | Data Collection and Cleaning |
| Sondos Abu-shenar| Database and Data Pipeline |
| Nour Alshorman| Analysis and Visualization |
