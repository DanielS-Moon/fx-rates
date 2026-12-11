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
├── Ingest.ipynb           # 1. APIs → Bronze: pulls the APIs, saves raw files + metadata
├── eda.ipynb              #    Checks what the Bronze data contains
├── bronzeToSilver.ipynb   # 2. Bronze → Silver: cleans Bronze into 5 tables + checks
├── silverToGold.ipynb     # 3. Silver → Gold: builds the star schema + checks
├── bronze/
│   ├── <source>/<endpoint>/ingest_date=YYYY-MM-DD/run=HHMMSS/
│   │   ├── <source>_<endpoint>_<date>_<time>[_pageN].json        # raw response, byte for byte
│   │   └── <source>_<endpoint>_<date>_<time>[_pageN].meta.json   # metadata about the pull
│   └── _manifest.csv      # one row per file ever saved, with its validation result
├── silver/                # cleaned tables, one CSV each
├── gold/                  # star schema tables, one CSV each
├── logs/
│   └── transformation_log.csv   # every step of every run: when, what, input, output, records, who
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

`.env` holds your SQL Server login and is never committed (it's in `.gitignore`). Optionally add `PIPELINE_USER=Your Name` to `.env`: that name goes in the transformation log's `performed_by` column (otherwise your computer login is used).

## Run order

Run each notebook with Restart & Run All, in this order (or from the terminal: `jupyter nbconvert --to notebook --execute <notebook>`):

1. **`Ingest.ipynb`**: pulls the APIs into a new Bronze pull and validates it (13 checks).
2. **`eda.ipynb`** (optional): checks what the newest pull contains.
3. **`bronzeToSilver.ipynb`**: builds `source`, `currency`, `business_calendar`, `fx_rate_daily` and `treasury_rate` in `silver/`; saves only if all 15 checks pass.
4. **`silverToGold.ipynb`**: builds `calendar`, `source`, `currency`, `daily_rate` and `treasury_rate` in `gold/`; saves only if all 16 checks pass.
5. **`goldToSQL`** (next): loads Gold into SQL Server with lookup tables and views.

## How Bronze works

- **Raw stays raw:** each API response is saved exactly as received, and the business calendar CSV from `source_files/` is copied into `bronze/calendar/` the same way. Metadata (URL, time pulled, record count, size, content hash, run ID) goes in a `.meta.json` file next to it.
- **Never overwritten:** every run saves into its own `ingest_date=…/run=HHMMSS/` folder, and the notebook refuses to replace a file that already exists. The manifest only ever gains rows. Silver reads the newest pull that passed validation, so the same record appearing in several pulls still ends up once in Silver.
- **Paging and limits:** Treasury returns its rows in pages (5,000 per page, so today's ~7,200 rows are 2 pages); the notebook asks for every page and checks that the rows add up to Treasury's own total. Every call is followed by a 1-second pause, failed calls are retried (after 2s, then 4s), and a "429 Too Many Requests" answer makes it wait as long as the API asks.
- **Never half-saved:** if a call still fails after its retries, the run stops, the log records `PULL FAILED`, and that run's files never reach the manifest, so Silver keeps using the last complete pull.
- **Portable:** no hard-coded paths. Everything is built from the project folder, which defaults to the notebook's folder and can be overridden with `FX_PROJECT_ROOT` in `.env`.
- **Automatable:** one parameters cell, no manual steps, retries on network errors, and it fails loudly if a source can't be pulled.
- **Validated:** before pulling, the notebook works out how much data to expect from the dates alone (weekdays, quarter ends, calendar days). After pulling, 13 checks compare that with what actually arrived; the manifest records `passed` or `failed` for each source, and the run stops with an error if any check fails. A failed pull is never used by Silver.
- **Dates are UTC:** the `ingest_date` folder uses the UTC date, so a run after 7 PM Eastern lands in the next day's folder.

## Transformation log

`logs/transformation_log.csv` records every step of every run, from all three notebooks: `logged_at` (UTC), `run_id`, `notebook`, `action`, `input`, `output`, `records` and `performed_by`. API calls log the exact URL requested and how many records came back; Silver and Gold log every row they remove or fill, every check result and every table they save. Rows are only ever added.

## Idempotency

- **Bronze** adds a new pull on every run by design (see above).
- **Silver and Gold** rebuild every table from the layer before and **replace** last run's files, so running a notebook twice on the same input gives byte-for-byte the same files. To check: run `bronzeToSilver.ipynb` or `silverToGold.ipynb` twice and compare the row counts in the log.

## Status

| Layer | Status |
| --- | --- |
| Bronze | Done: `Ingest.ipynb`, 4 API endpoints (Treasury paged) + the business calendar, 13 validation checks |
| EDA | Done: findings at the bottom of `eda.ipynb` |
| Silver | Done: `bronzeToSilver.ipynb`, 5 tables, 15 checks (ERD in `docs/silver_erd.md`) |
| Gold | Done: `silverToGold.ipynb`, star schema of 5 tables, 16 checks (ERD in `docs/gold_erd.md`) |
| SQL Server | Next: `goldToSQL`, lookup tables, views, analysis queries |

## Documentation

All planning documents are in **[`docs/`](docs/)**:

- **Solution design document:** [`docs/FX_Rates_Project_SDD.docx`](docs/FX_Rates_Project_SDD.docx) (Word) (sources, Bronze design, EDA, Silver model, Bronze → Silver and Silver → Gold mappings)
- **Gold layer ERD:** [`docs/gold_erd.md`](docs/gold_erd.md) (Mermaid, renders on GitHub)
- **Silver layer ERD:** [`docs/silver_erd.md`](docs/silver_erd.md) (Mermaid, renders on GitHub)

## Data in the repo

Raw and cleaned data (`bronze/`, `silver/`, `gold/`) is not committed: run the notebooks to rebuild it. The business calendar in `source_files/` is committed, because it can't be re-downloaded, and so is `logs/transformation_log.csv`, the audit trail of every run.
