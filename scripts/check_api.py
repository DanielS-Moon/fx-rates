import requests
from datetime import date, timedelta

# A date one week ago, so the Bank of Canada call only asks for a few days of data
week_ago = (date.today() - timedelta(days=7)).isoformat()

# Small test URLs: just the latest data, not the full history
tests = {
    "Bank of Canada": (
        "https://www.bankofcanada.ca/valet/observations/group/FX_RATES_DAILY/json"
        f"?start_date={week_ago}"
    ),
    "Frankfurter": "https://api.frankfurter.dev/v1/latest?base=USD",
    "Treasury": (
        "https://api.fiscaldata.treasury.gov/services/api/fiscal_service"
        "/v1/accounting/od/rates_of_exchange?sort=-record_date&page[size]=1"
    ),
}

for name, url in tests.items():
    print(f"\n{name}")
    try:
        response = requests.get(url, timeout=30)            # the GET call
        print("  Status:", response.status_code)            # 200 means OK
        print("  Time:", round(response.elapsed.total_seconds(), 2), "seconds")

        data = response.json()                              # turn the reply into Python data

        # Print one real value from each source, to prove the data came back
        if name == "Bank of Canada":
            last_day = data["observations"][-1]
            print("  Latest:", last_day["d"], "| CAD per USD =", last_day["FXUSDCAD"]["v"])
        elif name == "Frankfurter":
            print("  Latest:", data["date"], "| CAD per USD =", data["rates"]["CAD"])
        else:
            row = data["data"][0]
            print("  Latest:", row["record_date"], "|", row["country_currency_desc"], "=", row["exchange_rate"])

    except Exception as error:
        print("  FAILED:", error)                           # show the problem, then keep going