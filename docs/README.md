# Planning documents

Everything used to plan and design the FX Rates pipeline.

| File | What it is |
| --- | --- |
| `solution_design.pdf` | Solution design document (SDD): sources, Bronze design, EDA findings, Silver model, business calendar, model check, decisions, plus the **Bronze → Silver** and **Silver → Gold** mappings |
| [`gold_erd.md`](gold_erd.md) | **Gold layer ERD** (Mermaid): star schema with `dim_date`, `dim_source`, `dim_currency`, `fact_daily_rate`, `fact_treasury_rate` |
| [`silver_erd.md`](silver_erd.md) | **Silver layer ERD** (Mermaid): `source`, `currency`, `business_calendar`, `fx_rate_daily`, `treasury_rate` |
| `gold_erd.png`, `silver_erd.png` | The same diagrams as images, for slides |
| `gold_erd.mmd`, `silver_erd.mmd` | Mermaid source only, for editing at [mermaid.live](https://mermaid.live) |

## Gold layer at a glance

Gold is a star schema. Three dimensions describe **when** (`dim_date`, from the client's business calendar, fiscal year starting July 1), **who published** (`dim_source`: BOC, ECB, TREASURY) and **which currency** (`dim_currency`). Two facts hold the numbers:

- `fact_daily_rate`: one row per client business day × source × currency, with the rate per 1 USD, a carry-forward flag for days a source didn't publish, and the daily % change.
- `fact_treasury_rate`: one row per Treasury country-currency × quarter end, with the official rate, the Bank of Canada and ECB rates on the same day, the % gaps, and any mid-quarter revision.

Each business question (Q1–Q9, B1, B2) is a view over these five tables; see the Silver → Gold section of the SDD.

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_DAILY_RATE : "rate date"
    DIM_SOURCE ||--o{ FACT_DAILY_RATE : "published by"
    DIM_CURRENCY ||--o{ FACT_DAILY_RATE : "rates for"
    DIM_DATE ||--o{ FACT_TREASURY_RATE : "qtr end"
    DIM_CURRENCY |o--o{ FACT_TREASURY_RATE : "official rate for"

    DIM_DATE {
        date calendar_date PK
        int calendar_year
        int calendar_month
        int fiscal_year
        int fiscal_quarter
        int fiscal_period
        bit is_business_day
        bit is_month_end
        bit is_quarter_end
    }
    DIM_SOURCE {
        varchar source_code PK
        varchar source_name
    }
    DIM_CURRENCY {
        char currency_code PK
        varchar currency_name
        varchar coverage
    }
    FACT_DAILY_RATE {
        date rate_date PK, FK
        varchar source_code PK, FK
        char currency_code PK, FK
        decimal rate_per_usd
        date published_date
        bit is_carried_forward
        decimal pct_change
        bit is_after_gap
    }
    FACT_TREASURY_RATE {
        date record_date PK, FK
        varchar country_currency_desc PK
        char currency_code FK
        decimal official_rate
        decimal boc_rate
        decimal ecb_rate
        decimal boc_gap_pct
        decimal ecb_gap_pct
        decimal revised_rate
        date revision_date
        decimal revision_pct
    }
```
