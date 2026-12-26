from pymongo import MongoClient

# ==========================
# MongoDB Connection
# ==========================

import os
MONGO_URI = os.environ["MONGO_URI"]

client = MongoClient(MONGO_URI)

db = client["CrimeAnalysisDB"]

collection = db["crime_reports"]


# ==========================
# Query 1: Crimes by City
# ==========================

def crimes_by_city():
    print("\n========== Crimes by City ==========\n")

    pipeline = [
        {
            "$group": {
                "_id": "$city",
                "Total Crimes": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "Total Crimes": -1
            }
        }
    ]

    for row in collection.aggregate(pipeline):
        print(row)


# ==========================
# Query 2: Crimes by Type
# ==========================

def crimes_by_type():
    print("\n========== Crimes by Type ==========\n")

    pipeline = [
        {
            "$group": {
                "_id": "$crime_type",
                "Total Crimes": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "Total Crimes": -1
            }
        }
    ]

    for row in collection.aggregate(pipeline):
        print(row)


# ==========================
# Query 3: Crimes by Region
# ==========================

def crimes_by_region():
    print("\n========== Crimes by Region ==========\n")

    pipeline = [
        {
            "$group": {
                "_id": "$region_name",
                "Total Crimes": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "Total Crimes": -1
            }
        }
    ]

    for row in collection.aggregate(pipeline):
        print(row)


# ==========================
# Query 4: Crimes by Severity
# ==========================

def crimes_by_severity():
    print("\n========== Crimes by Severity ==========\n")

    pipeline = [
        {
            "$group": {
                "_id": "$severity_flag",
                "Total Crimes": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "Total Crimes": -1
            }
        }
    ]

    for row in collection.aggregate(pipeline):
        print(row)


# ==========================
# Query 5: Top 10 Cities
# ==========================

def top_10_cities():
    print("\n========== Top 10 Cities ==========\n")

    pipeline = [
        {
            "$group": {
                "_id": "$city",
                "Total Crimes": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "Total Crimes": -1
            }
        },
        {
            "$limit": 10
        }
    ]

    for row in collection.aggregate(pipeline):
        print(row)


# ==========================
# Query 6: Crimes by Month
# ==========================

def crimes_by_month():
    print("\n========== Crimes by Month ==========\n")

    pipeline = [
        {
            "$group": {
                "_id": "$year_month",
                "Total Crimes": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "_id": 1
            }
        }
    ]

    for row in collection.aggregate(pipeline):
        print(row)


# ==========================
# Query 7: Average Victims by Severity
# ==========================

def average_victims():
    print("\n========== Average Victims by Severity ==========\n")

    pipeline = [
        {
            "$group": {
                "_id": "$severity_flag",
                "Average Victims": {
                    "$avg": "$victims_count"
                }
            }
        }
    ]

    for row in collection.aggregate(pipeline):
        print(row)


# ==========================
# Query 8: Crimes by Priority Level
# ==========================

def crimes_by_priority():
    print("\n========== Crimes by Priority ==========\n")

    pipeline = [
        {
            "$group": {
                "_id": "$priority_level",
                "Total Crimes": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "Total Crimes": -1
            }
        }
    ]

    for row in collection.aggregate(pipeline):
        print(row)


# ==========================
# Run All Queries
# ==========================

crimes_by_city()
crimes_by_type()
crimes_by_region()
crimes_by_severity()
top_10_cities()
crimes_by_month()
average_victims()
crimes_by_priority()