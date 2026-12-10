# Planning documents

Everything used to plan and design the FX Rates pipeline.

| File | What it is |
| --- | --- |
| `solution_design.pdf` | Solution design document (SDD): sources, Bronze design, EDA findings, Silver model, business calendar, model check, decisions. Also includes the **Bronze → Silver** mapping (column by column) and the **Silver → Gold** mapping (star schema and one view per business question). |
| `gold_erd.png` | **Gold layer ERD**: star schema with `dim_date`, `dim_source`, `dim_currency`, `fact_daily_rate`, `fact_treasury_rate` |
| `silver_erd.png` | **Silver layer ERD**: `source`, `currency`, `business_calendar`, `fx_rate_daily`, `treasury_rate` |
| `gold_erd_quickdbd.txt`, `silver_erd_quickdbd.txt` | ERD source for [QuickDBD](https://app.quickdatabasediagrams.com): paste to edit the diagrams |
| `gold_erd.mmd`, `silver_erd.mmd` | The same ERDs in Mermaid (renders directly on GitHub) |

## Gold layer at a glance

Gold is a star schema. Three dimensions describe **when** (`dim_date`, from the client's business calendar, fiscal year starting July 1), **who published** (`dim_source`: BOC, ECB, TREASURY) and **which currency** (`dim_currency`). Two facts hold the numbers:

- `fact_daily_rate`: one row per client business day × source × currency, with the rate per 1 USD, a carry-forward flag for days a source didn't publish, and the daily % change.
- `fact_treasury_rate`: one row per Treasury country-currency × quarter end, with the official rate, the Bank of Canada and ECB rates on the same day, the % gaps, and any mid-quarter revision.

Each business question (Q1–Q9, B1, B2) is a view over these five tables. See the Silver → Gold section of the SDD.

![Gold ERD](gold_erd.png)
