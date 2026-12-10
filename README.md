# FX Rates: Exchange Rates From Two Central Banks

A Bronze → Silver → Gold data pipeline that merges three exchange-rate sources into one trusted set of daily rates, measures how far apart the sources are, and loads the result into SQL Server.

**Client:** the finance team of an importer with offices in the U.S. and Canada. The two offices use different rate sources and the numbers never quite match. They want one trusted table, and they want to know how far apart the sources really are.

## Sources

| Source | What it gives | Grain |
| --- | --- | --- |
| [Bank of Canada Valet](https://www.bankofcanada.ca/valet/docs) | Price in CAD of 1 unit of 23–26 currencies, from 2017-01-03 | Daily (business days) |
| [Frankfurter](https://frankfurter.dev/) (European Central Bank rates) | Rates for about 30 currencies, quoted per 1 USD | Daily (business days) |
| [U.S. Treasury Reporting Rates of Exchange](https://fiscaldata.treasury.gov/datasets/treasury-reporting-rates-exchange/treasury-reporting-rates-of-exchange) | Official rate for about 170 country-currencies (required third source, Option B) | Quarterly, plus mid-quarter revisions |
| Business calendar (`source_files/business_calendar.csv`, from Finance Ops) | The client's business days, U.S. holidays and fiscal periods (fiscal year starts July 1) | One row per day, 2000-07-01 to 2028-06-30 |

None of the APIs need a key.

## Folder layout

```
fx-rates/
├── ingestion.ipynb        # Bronze: pulls the APIs, saves raw files + metadata
├── eda.ipynb              # Checks what the Bronze data contains
├── silver.ipynb           # Silver: cleans Bronze into 5 tables + checks
├── bronze/
│   ├── <source>/ingest_date=YYYY-MM-DD/
│   │   ├── <source>_<endpoint>_YYYY-MM-DD.json        # raw response, byte for byte
│   │   └── <source>_<endpoint>_YYYY-MM-DD.meta.json   # metadata about the pull
│   └── _manifest.csv      # one row per source, endpoint and day
├── silver/                # cleaned tables, one CSV each
├── gold/                  # business-ready tables (later)
├── source_files/          # business calendar + Treasury currency mapping
├── docs/                  # planning documents: SDD, Silver and Gold ERDs
├── scripts/check_api.py   # quick test that all three APIs answer
├── .env.example           # settings template (copy to .env)
└── requirements.txt
```

## Setup

From the `fx-rates` folder:

```bash
python3 -m venv .venv                # create a virtual environment (once)
source .venv/bin/activate            # turn it on (every new terminal)
pip install -r requirements.txt
cp .env.example .env                 # then add your SQL Server password to .env
```

Already have a virtual environment one level up (for example `EYpython/.venv`)? Activate that one instead and skip the first line.

`.env` holds your SQL Server login and is never committed (it's in `.gitignore`).

## Run order

1. **`ingestion.ipynb`**: Run All, or from the terminal:
   `jupyter nbconvert --to notebook --execute ingestion.ipynb`
2. **`eda.ipynb`**: Run All, to check the newest pull.
3. **`silver.ipynb`**: Run All. Builds `source`, `currency`, `business_calendar`, `fx_rate_daily` and `treasury_rate` in `silver/`; saves only if all checks pass.
4. Load Silver into SQL Server, then build Gold (next).

## How Bronze works

- **Raw stays raw:** each API response is saved exactly as received, and the business calendar CSV from `source_files/` is copied into `bronze/calendar/` the same way. Metadata (URL, time pulled, record count, size, content hash, run ID) goes in a `.meta.json` file next to it.
- **Idempotent:** files are named by ingest date, so a second run on the same day replaces that day's files, and skips writing when the data hasn't changed (same content hash). The manifest replaces that day's rows instead of adding duplicates.
- **Portable:** no hard-coded paths. Everything is built from the project folder, which defaults to the notebook's folder and can be overridden with `FX_PROJECT_ROOT` in `.env`.
- **Automatable:** one parameters cell, no manual steps, retries on network errors, and it fails loudly if a source can't be pulled.
- **Validated:** before pulling, the notebook works out how much data to expect from the dates alone (weekdays, quarter ends, calendar days). After pulling, 11 checks compare that with what actually arrived; the manifest records `passed` or `failed` for each source, and the run stops with an error if any check fails.
- **Dates are UTC:** the `ingest_date` folder uses the UTC date, so a run after 7 PM Eastern lands in the next day's folder.

## Status

| Layer | Status |
| --- | --- |
| Bronze | Done: 4 API endpoints + the business calendar, 11 validation checks passing, idempotent (verified 2026-12-10) |
| EDA | Done: findings at the bottom of `eda.ipynb` |
| Silver | Built: `silver.ipynb`, 5 tables, 14 checks (ERD in `docs/silver_erd.md`) |
| Gold | Designed as a star schema (ERD in `docs/gold_erd.md`); build after Silver |

## Documentation

All planning documents are in **[`docs/`](docs/)**:

- **Solution design document:** [`docs/FX_Rates_Project_SDD.docx`](docs/FX_Rates_Project_SDD.docx) (Word) (sources, Bronze design, EDA, Silver model, Bronze → Silver and Silver → Gold mappings)
- **Gold layer ERD:** [`docs/gold_erd.md`](docs/gold_erd.md) (Mermaid, renders on GitHub)
- **Silver layer ERD:** [`docs/silver_erd.md`](docs/silver_erd.md) (Mermaid, renders on GitHub)

## Data in the repo

Raw and cleaned data (`bronze/`, `silver/`, `gold/`) is not committed: run `ingestion.ipynb` to rebuild it. The business calendar in `source_files/` is committed, because it can't be re-downloaded.
