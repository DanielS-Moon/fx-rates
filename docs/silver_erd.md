# Silver layer ERD

Five tables, cleaned from Bronze. Every daily rate is stored as units of currency per 1 USD, with the value the source published kept in `original_rate`.

```mermaid
erDiagram
    SOURCE ||--o{ FX_RATE_DAILY : publishes
    CURRENCY ||--o{ FX_RATE_DAILY : "priced in USD"
    BUSINESS_CALENDAR ||--o{ FX_RATE_DAILY : "rate date"
    CURRENCY |o--o{ TREASURY_RATE : "mapped to"
    BUSINESS_CALENDAR ||--o{ TREASURY_RATE : "quarter end"

    SOURCE {
        varchar source_code PK
        varchar source_name
    }
    CURRENCY {
        char currency_code PK
        varchar currency_name
    }
    BUSINESS_CALENDAR {
        date calendar_date PK
        int calendar_year
        int calendar_month
        varchar day_of_week
        int fiscal_year
        int fiscal_quarter
        int fiscal_period
        bit is_weekend
        bit is_holiday
        varchar holiday_name
        bit is_business_day
        bit is_last_business_day_of_period
        bit is_last_business_day_of_quarter
    }
    FX_RATE_DAILY {
        date rate_date PK, FK
        varchar source_code PK, FK
        char currency_code PK, FK
        decimal rate_per_usd
        decimal original_rate
        datetime2 ingested_at
    }
    TREASURY_RATE {
        date record_date PK, FK
        varchar country_currency_desc PK
        date effective_date PK
        char currency_code FK
        decimal exchange_rate
        datetime2 ingested_at
    }
```

| Table | One row is one… | Primary key |
| --- | --- | --- |
| `source` | rate publisher (BOC, ECB, TREASURY) | `source_code` |
| `currency` | currency | `currency_code` |
| `business_calendar` | calendar day, 2000-07-01 to 2028-06-30 | `calendar_date` |
| `fx_rate_daily` | rate for one currency, from one source, on one day | `rate_date` + `source_code` + `currency_code` |
| `treasury_rate` | official Treasury rate for one country-currency at one quarter end | `record_date` + `country_currency_desc` + `effective_date` |
