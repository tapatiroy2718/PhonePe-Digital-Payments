-- Value is shown in lakh crore rupees (1 lakh crore = 1e12).

-- 0. Test: district counts must equal state counts. Expected: 0 rows
SELECT d.state, d.year, d.quarter
FROM (SELECT state, year, quarter, SUM(count) c FROM map_trans GROUP BY 1, 2, 3) d
JOIN (SELECT state, year, quarter, SUM(count) c FROM agg_trans GROUP BY 1, 2, 3) s USING (state, year, quarter)
WHERE d.c <> s.c;

-- 1. Yearly value, growth and average transaction
WITH y AS (SELECT year, SUM(amount) amt, SUM(count) cnt FROM map_trans GROUP BY year)
SELECT year, ROUND((amt / 1e12)::numeric, 1) AS lakh_crore, ROUND((amt / cnt)::numeric) AS avg_rupees,
       CASE WHEN year < 2026 THEN ROUND(((amt / LAG(amt) OVER (ORDER BY year) - 1) * 100)::numeric, 1) END AS growth_pct
FROM y ORDER BY year;

-- 2. CAGR 2018 to 2025
SELECT ROUND(((POWER(SUM(amount) FILTER (WHERE year = 2025) / SUM(amount) FILTER (WHERE year = 2018), 1.0 / 7) - 1) * 100)::numeric, 1) AS cagr_pct
FROM map_trans;

-- 3. Transaction mix by year
SELECT year, transaction_type, ROUND(100.0 * SUM(count) / SUM(SUM(count)) OVER (PARTITION BY year), 1) AS share_pct
FROM agg_trans GROUP BY year, transaction_type ORDER BY year, transaction_type;

-- 4. Top 10 states in 2025, with running share
WITH s AS (SELECT state, SUM(amount) amt FROM map_trans WHERE year = 2025 GROUP BY state)
SELECT RANK() OVER (ORDER BY amt DESC) AS rank, state, ROUND((amt / 1e12)::numeric, 1) AS lakh_crore,
       ROUND((100 * SUM(amt) OVER (ORDER BY amt DESC) / SUM(amt) OVER ())::numeric, 1) AS running_share_pct
FROM s ORDER BY amt DESC LIMIT 10;

-- 5. Largest district in each state, 2025
SELECT state, district, ROUND((amt / 1e7)::numeric) AS crore FROM (
  SELECT state, district, SUM(amount) amt, ROW_NUMBER() OVER (PARTITION BY state ORDER BY SUM(amount) DESC) rn
  FROM map_trans WHERE year = 2025 GROUP BY state, district) x
WHERE rn = 1 ORDER BY amt DESC;

-- 6. Users per merchant at the end of 2025, and merchants needed to reach the India average
WITH j AS (SELECT u.state, u.registered_count us, m.registered_count me FROM agg_user u JOIN agg_merchant m USING (state, year, quarter) WHERE year = 2025 AND quarter = 4),
     a AS (SELECT SUM(us)::numeric / SUM(me) AS r FROM j)
SELECT state, ROUND(us::numeric / me, 1) AS users_per_merchant, GREATEST(ROUND(us / r - me), 0) AS merchants_needed
FROM j, a ORDER BY merchants_needed DESC LIMIT 12;
