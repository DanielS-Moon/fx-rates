import json
import os
import requests
from datetime import date

# Today's date as text, e.g. "2026-11-30". Used in URLs and file names.
today = date.today().isoformat()

# Make sure the bronze folder exists (does nothing if it already does)
os.makedirs("bronze", exist_ok=True)

# The three sources: a short name for each, and the URL from your brief
sources = {
    "boc": (
        "https://www.bankofcanada.ca/valet/observations/group/FX_RATES_DAILY/json"
        f"?start_date=2017-01-03&end_date={today}"
    ),
    "frankfurter": f"https://api.frankfurter.dev/v1/2017-01-03..{today}?base=USD",
    "treasury": (
        "https://api.fiscaldata.treasury.gov/services/api/fiscal_service"
        "/v1/accounting/od/rates_of_exchange"
        "?filter=record_date:gte:2017-01-01&page[size]=10000"
    ),
}

for name, url in sources.items():
    print(f"Pulling {name}...")
    response = requests.get(url, timeout=120)  # call the API (wait up to 2 min)
    response.raise_for_status()                # stop with an error if it failed

    file_path = f"bronze/{name}_{today}.json"
    with open(file_path, "w") as f:
        json.dump(response.json(), f)          # save exactly what we received

    print(f"  Saved {file_path}")

print("Done!")