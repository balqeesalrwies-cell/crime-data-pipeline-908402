from pymongo import MongoClient
import pandas as pd

# ==========================
# MongoDB Connection
# ==========================

MONGO_URI = "mongodb+srv://sondoss2244_db_user:qBOSvi92BgeteztJ@cluster0.ggcpoxf.mongodb.net/?compressors=zlib"

client = MongoClient(MONGO_URI)

db = client["CrimeAnalysisDB"]
collection = db["crime_reports"]

# حذف البيانات القديمة حتى لا تتكرر
collection.delete_many({})

# ==========================
# Read Dataset
# ==========================

df = pd.read_parquet("data/crime_clean.parquet")

# تحويل crime_date إلى datetime
df["crime_date"] = pd.to_datetime(df["crime_date"])

# إذا كان year_month موجودًا نحوله إلى نص
if "year_month" in df.columns:
    df["year_month"] = df["year_month"].astype(str)

# تحويل البيانات إلى Dictionary
records = df.to_dict(orient="records")

# رفع البيانات إلى MongoDB
collection.insert_many(records)

print(f"✅ Successfully uploaded {len(records)} records to MongoDB.")
