from pymongo import MongoClient
import pandas as pd
import datetime

# رابط MongoDB
import os
MONGO_URI = os.environ["MONGO_URI"]

# الاتصال
client = MongoClient(MONGO_URI)

# قاعدة البيانات
db = client["CrimeAnalysisDB"]

# Collection
collection = db["crime_reports"]

# قراءة الملف
df = pd.read_parquet("data/crime_clean.parquet")

# تحويل عمود crime_date فقط إذا كان من نوع datetime.date
df["crime_date"] = df["crime_date"].apply(
    lambda x: datetime.datetime.combine(x, datetime.time.min)
    if isinstance(x, datetime.date) and not isinstance(x, datetime.datetime)
    else x
)

# تحويل البيانات إلى Dictionary
records = df.to_dict(orient="records")

# رفع البيانات
collection.insert_many(records)

print("✅ Data uploaded successfully!")