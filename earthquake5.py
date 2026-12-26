import requests
import pandas as pd
import numpy as np
import re
from datetime import datetime
from sqlalchemy import create_engine, URL, text


url = "https://earthquake.usgs.gov/fdsnws/event/1/query"

all_records = []
start_year = datetime.now().year - 5
end_year = datetime.now().year

for year in range(start_year, end_year + 1):
    for month in range(1, 13):
        start_date = f"{year}-{month:02d}-01"
        if month == 12:
            end_date = f"{year+1}-01-01"
        else: 
            end_date = f"{year}-{month+1:02d}-01"

        params = {
            "format": "geojson",
            "starttime": start_date,
            "endtime": end_date,
            "minmagnitude": 3
        }

        response = requests.get(url, params=params)
        if response.status_code != 200:
            print(f"Failed for {start_date}: {response.text[:200]}")
            continue
        try:
            data = response.json()
            #print(data)
        except Exception as e:
            print(f"Json error for {start_date}: {e}")
            continue

        for f in data["features"]:
            p = f["properties"]
            g = f["geometry"]["coordinates"]
            all_records.append({
                "id": f.get("id"),
                "time": pd.to_datetime(p.get("time"), unit="ms"),
                "updated": pd.to_datetime(p.get("updated"), unit="ms"),
                "latitude": g[1] if g else None,
                "longitude": g[0] if g else None,
                "depth_km": g[2] if g else None,
                "mag": p.get("mag"),
                "magType": p.get("magType"),
                "place": p.get("place"),
                "status": p.get("status"),
                "tsunami": p.get("tsunami"),
                "sig": p.get("sig"),      # Significance score
                "net": p.get("net"),      # Network ID
                "nst": p.get("nst"),      # Number of stations
                "dmin": p.get("dmin"),    # Min. distance to station
                "rms": p.get("rms"),      # RMS residuals
                "gap": p.get("gap"),      # Azimuthal gap
                "magError": p.get("magError"),
                "depthError": p.get("depthError"),
                "magNst": p.get("magNst"),
                "locationSource": p.get("locationSource"),
                "magSource": p.get("magSource"),
                "types": p.get("types"),
                "ids": p.get("ids"),
                "sources": p.get("sources"),
                "type": p.get("type")  # Event type
            })

df = pd.DataFrame(all_records)

# print("Rows:", df.shape[0])
# print("Columns:", df.shape[1])
# print(df.head())
# print(df)
print("Before Cleaning Null Values", df.isnull().sum());

# numeric column apply median
numeric_columns = ['nst', 'dmin', 'rms', 'gap']

for col in numeric_columns:
    df[col] = df[col].fillna(df[col].median())

# string value applying mode category column 
df['place'] = df['place'].fillna(df['place'].mode()[0])

# string value applying unknown for all the column due to all the values 
df['locationSource'] = df['locationSource'].fillna('Unknown')

df['magSource'] = df['magSource'].fillna('Unknown')

# Changing the value due to all the columns having null
columns = ['magError', 'depthError', 'magNst']

df[columns] = df[columns].fillna(np.nan)

# after Clean seeing the record 
print("After Cleaning Null Values", df.isnull().sum());
df.to_csv("earthquake_data.csv", index=False)
print("CSV file saved successfully!")

# ==========================================
# CONNECT TO MYSQL
# ==========================================
connection_url = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password="Root@123456",
    host="127.0.0.1",
    port=3306,
    database="earthquake_db"
)

engine = create_engine(connection_url)

print("\nMySQL connection created successfully!")

# ==========================================
# STEP 7: INSERT DATA INTO MYSQL
# ==========================================

df.to_sql(
    name="earthquakes",
    con=engine,
    if_exists="replace",
    index=False,
    chunksize=1000
)

print("\nEarthquake table created successfully!")
print("All records inserted into MySQL!")

#  VERIFY MYSQL RECORDS
# ==========================================

with engine.connect() as connection:

    result = connection.execute(
        text("SELECT COUNT(*) FROM earthquakes")
    )

    print("\nTotal records in MySQL:", result.scalar())


# ==========================================
#  CLOSE CONNECTION
# ==========================================

engine.dispose()

print("\nEarthquake project completed successfully!")
