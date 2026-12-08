-- sql/schema.sql
-- Creates the naira_rates warehouse table

-- Main table: raw + clean rates from pipeline
CREATE TABLE naira_rates (
    id SERIAL PRIMARY KEY,
    base_currency VARCHAR(10) NOT NULL,      -- USD, EUR, GBP
    target_currency VARCHAR(10) DEFAULT 'NGN',
    rate NUMERIC(12,2) NOT NULL,              -- 1 USD = 1387.00 NGN
    inverse_rate NUMERIC(12,6),               -- 1 NGN in USD
    date_fetched TIMESTAMP NOT NULL,          -- When rate was published
    source VARCHAR(100) DEFAULT 'open.er-api.com',
    ingested_at TIMESTAMP DEFAULT NOW(),      -- When pipeline loaded it
    UNIQUE(base_currency, date_fetched)       -- No duplicates
);

-- Analysis table: for Slide 7 - daily summary
CREATE TABLE daily_summary (
    id SERIAL PRIMARY KEY,
    currency VARCHAR(10) NOT NULL,
    day DATE NOT NULL,
    avg_rate NUMERIC(12,2),
    min_rate NUMERIC(12,2),
    max_rate NUMERIC(12,2),
    pct_change NUMERIC(6,2),                  -- Daily % change
    ma_7_day NUMERIC(12,2),                   -- 7-day moving average
    is_big_move BOOLEAN DEFAULT FALSE,        -- TRUE if move > 2%
    UNIQUE(currency, day)
);