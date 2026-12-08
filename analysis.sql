-- sql/analysis.sql
-- Analysis queries for NairaWatch

-- Q1. How did each currency move week by week, last 60 days?
SELECT
    base_currency AS currency,
    DATE_TRUNC('week', date_fetched)::date AS week_start,
    ROUND(AVG(rate), 2) AS avg_rate,
    ROUND(MIN(rate), 2) AS min_rate,
    ROUND(MAX(rate), 2) AS max_rate,
    COUNT(*) AS days_count
FROM naira_rates
WHERE date_fetched >= CURRENT_DATE - INTERVAL '60 days'
GROUP BY base_currency, DATE_TRUNC('week', date_fetched)
ORDER BY base_currency, week_start;
-- Q2. Best (lowest) and worst (highest) day to buy each currency?
SELECT DISTINCT ON (base_currency)
    base_currency AS currency,
    date_fetched::date AS best_day,
    ROUND(rate, 2) AS best_rate
FROM naira_rates
WHERE date_fetched >= CURRENT_DATE - INTERVAL '60 days'
ORDER BY base_currency, rate ASC;

-- Q3. 7-day moving average per currency, is today above or below it?
WITH last_7 AS (
    SELECT
        base_currency,
        ROUND(AVG(rate), 2) AS ma_7_day
    FROM naira_rates
    WHERE date_fetched >= CURRENT_DATE - INTERVAL '7 days'
    GROUP BY base_currency
),
today AS (
    SELECT DISTINCT ON (base_currency)
        base_currency,
        ROUND(rate, 2) AS today_rate,
        date_fetched::date AS today_date
    FROM naira_rates
    WHERE date_fetched >= CURRENT_DATE - INTERVAL '60 days'
    ORDER BY base_currency, date_fetched DESC
)
SELECT
    t.base_currency AS currency,
    t.today_date,
    t.today_rate,
    l.ma_7_day,
    ROUND(t.today_rate - l.ma_7_day, 2) AS diff,
    CASE
        WHEN t.today_rate > l.ma_7_day THEN 'ABOVE - Expensive, wait if you can'
        WHEN t.today_rate < l.ma_7_day THEN 'BELOW - Cheap, good time to buy'
        ELSE 'AT Average'
    END AS signal
FROM today t
JOIN last_7 l ON t.base_currency = l.base_currency
ORDER BY t.base_currency;

-- Q4. Which days had a daily move larger than 2%, and for which currencies?
WITH daily AS (
    SELECT
        base_currency,
        date_fetched::date AS day,
        ROUND(AVG(rate), 2) AS rate
    FROM naira_rates
    WHERE date_fetched >= CURRENT_DATE - INTERVAL '60 days'
    GROUP BY base_currency, date_fetched::date
),
with_prev AS (
    SELECT
        *,
        LAG(rate) OVER (PARTITION BY base_currency ORDER BY day) AS prev_rate
    FROM daily
)
SELECT
    base_currency AS currency,
    day,
    prev_rate,
    rate AS today_rate,
    ROUND(((rate - prev_rate) / prev_rate * 100), 2) AS pct_change
FROM with_prev
WHERE prev_rate IS NOT NULL
  AND ABS((rate - prev_rate) / prev_rate * 100) > 2
ORDER BY day, base_currency;

-- Q5. Which currency has been most volatile?
SELECT
    base_currency AS currency,
    COUNT(*) AS days,
    ROUND(AVG(rate), 2) AS avg_rate,
    ROUND(MIN(rate), 2) AS min_rate,
    ROUND(MAX(rate), 2) AS max_rate,
    ROUND(MAX(rate) - MIN(rate), 2) AS range_ngn,
    ROUND(STDDEV(rate), 2) AS stddev,
    ROUND(STDDEV(rate) / AVG(rate) * 100, 2) AS volatility_pct
FROM naira_rates
WHERE date_fetched >= CURRENT_DATE - INTERVAL '60 days'
GROUP BY base_currency
ORDER BY volatility_pct DESC;