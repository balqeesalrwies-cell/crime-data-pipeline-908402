from pymongo import MongoClient
import pandas as pd
import os

# ==============================
# MongoDB Connection
# ==============================

MONGO_URI = "mongodb+srv://sondoss2244_db_user:qBOSvi92BgeteztJ@cluster0.ggcpoxf.mongodb.net/?compressors=zlib"

client = MongoClient(MONGO_URI)

db = client["CrimeAnalysisDB"]
collection = db["crime_reports"]

# إنشاء مجلد النتائج
os.makedirs("results", exist_ok=True)


def export_query(filename, pipeline, id_name):
    results = list(collection.aggregate(pipeline))

    df = pd.DataFrame(results)

    if "_id" in df.columns:
        df.rename(columns={"_id": id_name}, inplace=True)

    df.to_csv(f"results/{filename}.csv", index=False)

    print(f"✅ {filename}.csv created")


# =====================================
# Crimes by City
# =====================================

export_query(
    "crimes_by_city",
    [
        {"$group": {"_id": "$city", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"Total Crimes": -1}}
    ],
    "City"
)

# =====================================
# Crimes by Type
# =====================================

export_query(
    "crimes_by_type",
    [
        {"$group": {"_id": "$crime_type", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"Total Crimes": -1}}
    ],
    "Crime Type"
)

# =====================================
# Crimes by Region
# =====================================

export_query(
    "crimes_by_region",
    [
        {"$group": {"_id": "$region_name", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"Total Crimes": -1}}
    ],
    "Region"
)

# =====================================
# Crimes by Severity
# =====================================

export_query(
    "crimes_by_severity",
    [
        {"$group": {"_id": "$severity_flag", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"Total Crimes": -1}}
    ],
    "Severity"
)

# =====================================
# Crimes by Month
# =====================================

export_query(
    "crimes_by_month",
    [
        {"$group": {"_id": "$year_month", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ],
    "Month"
)

# =====================================
# Top 10 Cities
# =====================================

export_query(
    "top_10_cities",
    [
        {"$group": {"_id": "$city", "Total Crimes": {"$sum": 1}}},
        {"$sort": {"Total Crimes": -1}},
        {"$limit": 10}
    ],
    "City"
)

# =====================================
# Average Victim Age
# =====================================

export_query(
    "average_victim_age",
    [
        {
            "$group": {
                "_id": "$severity_flag",
                "Average Victim Age": {
                    "$avg": "$victim_age"
                }
            }
        }
    ],
    "Severity"
)

# =====================================
# Crimes by Priority
# =====================================

export_query(
    "crimes_by_priority",
    [
        {
            "$group": {
                "_id": "$priority_level",
                "Total Crimes": {
                    "$sum": 1
                }
            }
        },
        {
            "$sort": {
                "Total Crimes": -1
            }
        }
    ],
    "Priority"
)

# =====================================
# Crimes by Hour
# =====================================

export_query(
    "crimes_by_hour",
    [
        {
            "$group": {
                "_id": "$occ_hour",
                "Total Crimes": {
                    "$sum": 1
                }
            }
        },
        {
            "$sort": {
                "_id": 1
            }
        }
    ],
    "Hour"
)

print("\n🎉 All CSV files exported successfully!")
