# Gold layer ERD

A star schema: three dimensions (date, source, currency) around two fact tables. Each business question is a view over these tables.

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

| Table | One row is one… | What it adds over Silver |
| --- | --- | --- |
| `dim_date` | calendar day | Business-day, fiscal month-end and quarter-end flags from the client's calendar |
| `dim_source` | rate publisher | — |
| `dim_currency` | currency | `coverage`: BOC only, ECB only or both |
| `fact_daily_rate` | client business day × source × currency | Carry-forward for days a source didn't publish, daily % change, gap flag |
| `fact_treasury_rate` | Treasury country-currency × quarter end | Official rate beside the BOC and ECB rates, % gaps, mid-quarter revisions |
