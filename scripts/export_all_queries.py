from pymongo import MongoClient
import pandas as pd
import os

# ==============================
# MongoDB Connection
# ==============================

import os
MONGO_URI = os.environ["MONGO_URI"]

client = MongoClient(MONGO_URI)

db = client["CrimeAnalysisDB"]
collection = db["crime_reports"]

# إنشاء مجلد لحفظ النتائج
os.makedirs("results", exist_ok=True)


def export_query(name, pipeline, id_name):
    """Run aggregation and save results to CSV"""
    results = list(collection.aggregate(pipeline))

    df = pd.DataFrame(results)

    if "_id" in df.columns:
        df.rename(columns={"_id": id_name}, inplace=True)

    file_path = f"results/{name}.csv"
    df.to_csv(file_path, index=False)

    print(f"✅ {name}.csv saved successfully")


# ===========================================
# 1. Crimes by City
# ===========================================

export_query(
    "crimes_by_city",
    [
        {"$group": {"_id": "$city", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"Total Crimes": -1}}
    ],
    "City"
)

# ===========================================
# 2. Crimes by Type
# ===========================================

export_query(
    "crimes_by_type",
    [
        {"$group": {"_id": "$crime_type", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"Total Crimes": -1}}
    ],
    "Crime Type"
)

# ===========================================
# 3. Crimes by Region
# ===========================================

export_query(
    "crimes_by_region",
    [
        {"$group": {"_id": "$region_name", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"Total Crimes": -1}}
    ],
    "Region"
)

# ===========================================
# 4. Crimes by Severity
# ===========================================

export_query(
    "crimes_by_severity",
    [
        {"$group": {"_id": "$severity_flag", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"Total Crimes": -1}}
    ],
    "Severity"
)

# ===========================================
# 5. Crimes by Month
# ===========================================

export_query(
    "crimes_by_month",
    [
        {"$group": {"_id": "$year_month", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ],
    "Month"
)

# ===========================================
# 6. Top 10 Cities
# ===========================================

export_query(
    "top_10_cities",
    [
        {"$group": {"_id": "$city", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"Total Crimes": -1}},
        {"$limit": 10}
    ],
    "City"
)

# ===========================================
# 7. Average Victim Age by Severity (0 = unknown)
# ===========================================

export_query(
    "average_victim_age_by_severity",
    [
        {"$match": {"victim_age": {"$gt": 0}}},
        {"$group": {"_id": "$severity_flag", "Average Victim Age": {"$avg": "$victim_age"}}}
    ],
    "Severity"
)

# ===========================================
# 8. Crimes by Priority
# ===========================================

export_query(
    "crimes_by_priority",
    [
        {
            "$group": {
                "_id": "$priority_level",
                "Total Crimes": {"$sum": 1}
            }
        },
        {
            "$sort": {"Total Crimes": -1}
        }
    ],
    "Priority"
)

# ===========================================
# 9. Crimes by Hour
# ===========================================

export_query(
    "crimes_by_hour",
    [
        {"$group": {"_id": "$occ_hour", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ],
    "Hour"
)

print("\n🎉 All CSV files have been created successfully!")