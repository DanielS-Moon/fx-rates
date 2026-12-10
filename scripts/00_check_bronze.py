import glob
import json

def latest(name):
    """Return the newest bronze file for a source, e.g. bronze/boc_2026-11-30.json"""
    return sorted(glob.glob(f"bronze/{name}_*.json"))[-1]

# ---- Bank of Canada ----
with open(latest("boc")) as f:
    boc = json.load(f)
days = boc["observations"]                       # a list, one item per day
print("BANK OF CANADA")
print("  Days:", len(days))
print("  First:", days[0]["d"], "  Last:", days[-1]["d"])
print("  Latest CAD per 1 USD:", days[-1]["FXUSDCAD"]["v"])

# ---- Frankfurter (ECB) ----
with open(latest("frankfurter")) as f:
    fr = json.load(f)
dates = sorted(fr["rates"])                      # the dates are the keys
print("\nFRANKFURTER (ECB)")
print("  Days:", len(dates))
print("  First:", dates[0], "  Last:", dates[-1])
print("  Latest CAD per 1 USD:", fr["rates"][dates[-1]]["CAD"])

# ---- Treasury ----
with open(latest("treasury")) as f:
    tr = json.load(f)
rows = tr["data"]                                # a list, one item per country per quarter
canada = [r for r in rows if r["country_currency_desc"] == "Canada-Dollar"]
newest = max(canada, key=lambda r: r["record_date"])
print("\nTREASURY")
print("  Rows:", len(rows))
print("  Latest Canada rate:", newest["exchange_rate"], "on", newest["record_date"])