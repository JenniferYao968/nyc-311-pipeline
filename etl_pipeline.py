import snowflake.connector as sf 
from snowflake.connector.pandas_tools import write_pandas
import requests
import pandas as pd

### EXTRACT
# NYC 311 Open Data API endpoint
API_URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"

# Parameters: get the most recent 100 records
params = {
    "$limit": 1000000, 
    "$order": "created_date DESC"
}

# Call the API
response = requests.get(API_URL, params=params)

# Check that the request worked
print("Status code:", response.status_code)

# Convert JSON response to Python objects
data = response.json()

# Convert to pandas DataFrame
df = pd.DataFrame(data)

# Inspect the result
print("Number of rows:", len(df))
print(df.head())

### LOAD
# ---------- Snowflake credentials (fill in) ----------
SNOWFLAKE_ACCOUNT = "OBWHKQN-JO71453"
SNOWFLAKE_USER = "JENNIFERYAO"
SNOWFLAKE_PASSWORD = "Yyf20030327!0327"

# ---------- Your project settings ----------
SNOWFLAKE_WAREHOUSE = "NYC_WH"
SNOWFLAKE_DATABASE = "NYC_DATA"
SNOWFLAKE_SCHEMA = "STG"
SNOWFLAKE_TABLE = "NYC_311_REQUESTS"

# ---------- Connect ----------
conn = sf.connect(    
	account=SNOWFLAKE_ACCOUNT,    
	user=SNOWFLAKE_USER,    
	password=SNOWFLAKE_PASSWORD,    
	warehouse=SNOWFLAKE_WAREHOUSE,    
	database=SNOWFLAKE_DATABASE,    
	schema=SNOWFLAKE_SCHEMA,
)

# ---------- Idempotent load (overwrite table each run) ----------
df = df.reset_index(drop=True)
success, nchunks, nrows, _ = write_pandas(    
	conn,    
	df,    
	table_name=SNOWFLAKE_TABLE,    
	database=SNOWFLAKE_DATABASE,    
	schema=SNOWFLAKE_SCHEMA,    
	overwrite=True,   # KEY: makes it idempotent (no duplicates)
)
print("Write success:", success, "| rows written:", nrows)

# ---------- Verify ----------
cur = conn.cursor()

cur.execute(f"SELECT COUNT(*) FROM {SNOWFLAKE_DATABASE}.{SNOWFLAKE_SCHEMA}.{SNOWFLAKE_TABLE}")

print("Rows currently in Snowflake:", cur.fetchone()[0])

cur.close()
conn.close()