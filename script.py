import requests
import os
import time  # add for sleep
import csv
from datetime import datetime
try:
    import snowflake.connector
except Exception:
    snowflake = None
    # We'll check and inform the user before attempting to use Snowflake
from dotenv import load_dotenv 
load_dotenv()

POLYGON_API_KEY=os.getenv("POLYGON_API_KEY")
if not POLYGON_API_KEY:
    raise SystemExit("POLYGON_API_KEY not set in environment/.env")
LIMIT=1000
DS = datetime.now().strftime('%Y-%m-%d')

def run_stock_job():
    print("Running stock job...")
url=f"https://api.massive.com/v3/reference/tickers?market=stocks&active=true&order=asc&limit={LIMIT}&sort=ticker&apiKey={POLYGON_API_KEY}"


response = requests.get(url)
tickers=[]
data = response.json()
print(data.keys())
for ticker in data['results']:
    ticker['bus_dt']=DS
    tickers.append(ticker)

#loop through data and add ticker symbols to tickers list until there is no next_url
while 'next_url' in data:

    # Store next_url before making request
    next_url = data['next_url']
    print("Fetching more tickers...", next_url)
    
    # Fixed request syntax and added retry logic
    while True:
        response = requests.get(next_url + f"&apiKey={POLYGON_API_KEY}")
        data = response.json()
        
        # Check for rate limit error
        if 'error' in data and 'exceeded' in str(data.get('error', '')):
            print("Rate limited, waiting 60 seconds...")
            time.sleep(60)  # Wait 60 seconds before retry
            continue
        break  # If no rate limit error, proceed
    
    # Only try to process results if they exist
    if 'results' in data:
        for ticker in data['results']:
            ticker['bus_dt']=DS
            tickers.append(ticker)
        time.sleep(1)  # Small delay between successful requests
    else:
        print("No results in response:", data)
        break

print(len(tickers))

example_ticker={
	'ticker': 'HOLOW', 
'name': 'MicroCloud Hologram Inc. Warrant', 
'market': 'stocks', 
'locale': 'us', 
'primary_exchange': 'XNAS', 
'type': 'WARRANT', 
'active': True, 
'currency_name': 'usd', 
'cik': '0001841209', 
'last_updated_utc': '2025-11-01T06:07:02.288631996Z',
'bus_dt': '2025-11-01'
}

# Write collected tickers to CSV with the same schema as example_ticker
fields = [
    'ticker', 'name', 'market', 'locale', 'primary_exchange',
    'type', 'active', 'currency_name', 'cik', 'last_updated_utc', 'bus_dt'
]

# Attempt to write to Snowflake if credentials are present, otherwise fall back to CSV
sf_user = os.getenv('SNOWFLAKE_USER')
sf_password = os.getenv('SNOWFLAKE_PASSWORD')
sf_account = os.getenv('SNOWFLAKE_ACCOUNT')
sf_warehouse = os.getenv('SNOWFLAKE_WAREHOUSE')
sf_database = os.getenv('SNOWFLAKE_DATABASE')
sf_schema = os.getenv('SNOWFLAKE_SCHEMA')
sf_table = os.getenv('SNOWFLAKE_TABLE', 'TICKERS')

if sf_user and sf_password and sf_account and sf_warehouse and sf_database and sf_schema and snowflake is not None:
    print("Connecting to Snowflake to write data...")
    try:
        conn = snowflake.connector.connect(
            user=sf_user,
            password=sf_password,
            account=sf_account,
            warehouse=sf_warehouse,
            database=sf_database,
            schema=sf_schema,
        )
        cur = conn.cursor()

        # Create table if not exists (simple schema based on example_ticker)
        create_sql = f"""
        CREATE TABLE IF NOT EXISTS {sf_table} (
            ticker VARCHAR,
            name VARCHAR,
            market VARCHAR,
            locale VARCHAR,
            primary_exchange VARCHAR,
            type VARCHAR,
            active BOOLEAN,
            currency_name VARCHAR,
            cik VARCHAR,
            last_updated_utc VARCHAR,
            bus_dt VARCHAR
        )
        """
        cur.execute(create_sql)

        insert_sql = f"INSERT INTO {sf_table} (ticker, name, market, locale, primary_exchange, type, active, currency_name, cik, last_updated_utc, bus_dt) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"

        rows = []
        for item in tickers:
            if isinstance(item, dict):
                row = (
                    item.get('ticker'),
                    item.get('name'),
                    item.get('market'),
                    item.get('locale'),
                    item.get('primary_exchange'),
                    item.get('type'),
                    item.get('active'),
                    item.get('currency_name'),
                    item.get('cik'),
                    item.get('last_updated_utc'),
                    item.get('bus_dt')
                )
            else:
                row = (str(item),) + (None,)*9 + (None,)
            rows.append(row)

        if rows:
            cur.executemany(insert_sql, rows)
            conn.commit()
            print(f"Inserted {len(rows)} rows into Snowflake table {sf_table}")
        else:
            print("No rows to insert into Snowflake")

    except Exception as e:
        print("Failed to write to Snowflake:", e)
    finally:
        try:
            cur.close()
            conn.close()
        except Exception:
            pass
else:
    if snowflake is None:
        print("snowflake-connector-python not installed. Falling back to CSV output. Install with: pip install snowflake-connector-python")
    else:
        print("Snowflake credentials incomplete or missing; falling back to CSV output.")

    out_file = 'tickers.csv'
    with open(out_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for item in tickers:
            # item may be a dict from API or a simple string; normalize to dict
            if isinstance(item, dict):
                row = {k: item.get(k, '') for k in fields}
            else:
                row = {k: '' for k in fields}
                row['ticker'] = str(item)
                row['bus_dt'] = DS
            writer.writerow(row)

    print(f"Wrote {out_file} with {len(tickers)} rows")


if __name__ == "__main__":
    run_stock_job()