import os
import pandas as pd
from pymongo import MongoClient

import os
MONGO_URI = os.environ["MONGO_URI"] 

client = MongoClient(MONGO_URI)
collection = client["CrimeAnalysisDB"]["crime_reports"]

fields = ["crime_id", "crime_date", "city", "region_name",
          "crime_type", "latitude", "longitude"]
projection = {f: 1 for f in fields} | {"_id": 0}

print("Loading data...")
df = pd.DataFrame(list(collection.find({}, projection)))

os.makedirs("results", exist_ok=True)
df.to_csv("results/crime_full.csv", index=False)
print("Done:", len(df))