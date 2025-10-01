import requests
import pandas as pd
import time

API_KEY = "c8adf4ff-aa38-4a9b-9588-75a029b8a006"
DELAY = 2                
OUTPUT_FILE = "coinmarketcap_max_data.xlsx"
LIMIT = 1000              
USED_CREDITS = 87       
MAX_MONTHLY_CREDITS = 10000


headers = {
    "Accepts": "application/json",
    "X-CMC_PRO_API_KEY": API_KEY
}

remaining_credits = MAX_MONTHLY_CREDITS - USED_CREDITS
print(f"Remaining credits: {remaining_credits}")


response = requests.get(
    "https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest",
    headers=headers,
    params={"start": 1, "limit": 1}
)
data = response.json()
total_coins = data["status"]["total_count"]
print(f"Total coins available: {total_coins}")


all_listings = []
start = 1
requests_done = 0
max_requests = remaining_credits

while start <= total_coins and requests_done < max_requests:
    params = {"start": start, "limit": LIMIT, "convert": "USD"}
    response = requests.get(
        "https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest",
        headers=headers, params=params
    )
    data = response.json()
    if "data" not in data or len(data["data"]) == 0:
        break
    all_listings.extend(data["data"])
    start += LIMIT
    requests_done += 1
    print(f"Fetched listings records: {start-LIMIT} - {start-1} | Requests done: {requests_done}")
    time.sleep(DELAY)


all_metadata = []
requests_done_meta = 0


max_metadata_requests = max_requests - requests_done

for coin in all_listings[:20]:
    if requests_done_meta >= max_metadata_requests:
        break
    coin_id = coin['id']
    response = requests.get(
        "https://pro-api.coinmarketcap.com/v1/cryptocurrency/info",
        headers=headers,
        params={"id": coin_id}
    )
    meta_data = response.json()
    if "data" in meta_data and str(coin_id) in meta_data["data"]:
        all_metadata.append(meta_data["data"][str(coin_id)])
    else:
        all_metadata.append({})
    requests_done_meta += 1
    print(f"Fetched metadata for coin ID: {coin_id} | Metadata requests done: {requests_done_meta}")
    time.sleep(DELAY)


df_listings = pd.json_normalize(all_listings)
df_metadata = pd.json_normalize(all_metadata)

df_full = pd.merge(df_listings, df_metadata, left_on="id", right_on="id", how="left")
df_full.to_excel(OUTPUT_FILE, index=False)

print(f"All data saved to {OUTPUT_FILE}")
print(f"Total records fetched: {len(all_listings)}")
print(f"Total requests used: {requests_done + requests_done_meta}")