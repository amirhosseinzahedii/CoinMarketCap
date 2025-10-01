import requests
import pandas as pd
import time
import logging
import os
from datetime import datetime

API_KEY = "c8adf4ff-aa38-4a9b-9588-75a029b8a006"
HEADERS = {"X-CMC_PRO_API_KEY": API_KEY}

BATCH_SIZE = 100          
REQUESTS_PER_MIN = 30    
SLEEP_BETWEEN_REQ = 60 / REQUESTS_PER_MIN
EXCEL_FILE = "cmc_latest_quotes_logger.xlsx"

logging.basicConfig(
    filename="cmc_logger.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s"
)


def get_all_ids():
    """گرفتن symbol -> id برای همه ارزها"""
    url = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/map"
    r = requests.get(url, headers=HEADERS)
    r.raise_for_status()
    data = r.json()["data"]
    return {coin["symbol"]: coin["id"] for coin in data}

def fetch_batch(ids_batch):
    """گرفتن quotes برای یک batch"""
    url = "https://pro-api.coinmarketcap.com/v2/cryptocurrency/quotes/latest"
    params = {"id": ",".join(str(i) for i in ids_batch), "convert": "USD"}
    r = requests.get(url, headers=HEADERS, params=params)
    r.raise_for_status()
    data = r.json()["data"]
    results = []
    timestamp = datetime.utcnow().isoformat()
    for coin_id, info in data.items():
        usd = info["quote"]["USD"]
        results.append({
            "timestamp": timestamp,
            "symbol": info["symbol"],
            "name": info["name"],
            "rank": info.get("cmc_rank"),
            "price": usd["price"],
            "volume_24h": usd["volume_24h"],
            "market_cap": usd["market_cap"],
            "percent_change_1h": usd.get("percent_change_1h"),
            "percent_change_24h": usd.get("percent_change_24h"),
            "percent_change_7d": usd.get("percent_change_7d"),
            "circulating_supply": info.get("circulating_supply"),
            "total_supply": info.get("total_supply"),
            "max_supply": info.get("max_supply")
        })
    return results

def save_to_excel(data, filename=EXCEL_FILE):
    """اضافه کردن داده‌ها به Excel"""
    df_new = pd.DataFrame(data)
    if os.path.exists(filename):
        df_existing = pd.read_excel(filename)
        df_combined = pd.concat([df_existing, df_new], ignore_index=True)
    else:
        df_combined = df_new
    df_combined.to_excel(filename, index=False)
    logging.info(f"Saved {len(df_new)} rows to {filename}")
    print(f"✅ Saved {len(df_new)} rows to {filename}")


if __name__ == "__main__":
    all_symbols = get_all_ids()
    all_ids = list(all_symbols.values())

    total = len(all_ids)
    print(f"Total coins to fetch: {total}")

    all_data = []
    for i in range(0, total, BATCH_SIZE):
        batch_ids = all_ids[i:i+BATCH_SIZE]
        try:
            batch_data = fetch_batch(batch_ids)
            all_data.extend(batch_data)
            print(f"Fetched batch {i//BATCH_SIZE + 1}/{(total+BATCH_SIZE-1)//BATCH_SIZE}")
            logging.info(f"Fetched batch {i//BATCH_SIZE + 1}")
        except Exception as e:
            print(f"⚠️ Error fetching batch {i//BATCH_SIZE + 1}: {e}")
            logging.error(f"Error fetching batch: {e}")
        time.sleep(SLEEP_BETWEEN_REQ)

    save_to_excel(all_data)