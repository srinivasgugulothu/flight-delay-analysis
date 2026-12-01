-- Flight Delay & On-Time Performance Analysis — SQL queries (SQLite)
-- Table: flights_clean (one row per operated flight; cancelled flights flagged)
-- On-time definition (industry standard, DOT/DGCA style): arrival delay <= 15 minutes.

-- Q1. Overall KPIs
SELECT
    COUNT(*)                                                        AS scheduled_flights,
    SUM(cancelled)                                                  AS cancelled_flights,
    ROUND(100.0 * SUM(cancelled) / COUNT(*), 2)                     AS cancellation_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN cancelled = 0 AND arr_delay <= 15 THEN 1 ELSE 0 END)
          / SUM(CASE WHEN cancelled = 0 THEN 1 ELSE 0 END), 2)      AS otp_pct,
    ROUND(AVG(CASE WHEN cancelled = 0 THEN dep_delay END), 2)       AS avg_dep_delay_min,
    ROUND(AVG(CASE WHEN cancelled = 0 THEN arr_delay END), 2)       AS avg_arr_delay_min
FROM flights_clean;

-- Q2. Carrier scorecard (carriers with >= 1,000 flights)
SELECT
    c.name                                                          AS airline,
    COUNT(*)                                                        AS flights,
    ROUND(100.0 * SUM(CASE WHEN f.cancelled = 0 AND f.arr_delay <= 15 THEN 1 ELSE 0 END)
          / SUM(CASE WHEN f.cancelled = 0 THEN 1 ELSE 0 END), 2)    AS otp_pct,
    ROUND(AVG(f.arr_delay), 2)                                      AS avg_arr_delay_min,
    ROUND(100.0 * SUM(f.cancelled) / COUNT(*), 2)                   AS cancellation_rate_pct,
    RANK() OVER (ORDER BY 100.0 * SUM(CASE WHEN f.cancelled = 0 AND f.arr_delay <= 15 THEN 1 ELSE 0 END)
                 / SUM(CASE WHEN f.cancelled = 0 THEN 1 ELSE 0 END) DESC) AS otp_rank
FROM flights_clean f
JOIN airlines c ON c.carrier = f.carrier
GROUP BY c.name
HAVING COUNT(*) >= 1000
ORDER BY otp_rank;

-- Q3. Delay propagation through the day (by scheduled departure hour)
SELECT
    hour                                                            AS sched_dep_hour,
    COUNT(*)                                                        AS flights,
    ROUND(AVG(dep_delay), 2)                                        AS avg_dep_delay_min,
    ROUND(100.0 * SUM(CASE WHEN dep_delay > 15 THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_dep_delayed
FROM flights_clean
WHERE cancelled = 0
GROUP BY hour
ORDER BY hour;

-- Q4. Monthly trend with month-over-month change (window function)
WITH monthly AS (
    SELECT month,
           COUNT(*) AS flights,
           AVG(arr_delay) AS avg_arr_delay,
           100.0 * SUM(CASE WHEN arr_delay <= 15 THEN 1 ELSE 0 END) / COUNT(*) AS otp_pct
    FROM flights_clean
    WHERE cancelled = 0
    GROUP BY month
)
SELECT month, flights,
       ROUND(avg_arr_delay, 2) AS avg_arr_delay_min,
       ROUND(otp_pct, 2)       AS otp_pct,
       ROUND(otp_pct - LAG(otp_pct) OVER (ORDER BY month), 2) AS otp_change_vs_prev_month
FROM monthly
ORDER BY month;

-- Q5. Worst 10 routes by average arrival delay (routes with >= 500 flights)
SELECT
    origin || '-' || dest                                           AS route,
    COUNT(*)                                                        AS flights,
    ROUND(AVG(arr_delay), 2)                                        AS avg_arr_delay_min,
    ROUND(100.0 * SUM(CASE WHEN arr_delay <= 15 THEN 1 ELSE 0 END) / COUNT(*), 2) AS otp_pct
FROM flights_clean
WHERE cancelled = 0
GROUP BY origin, dest
HAVING COUNT(*) >= 500
ORDER BY avg_arr_delay_min DESC
LIMIT 10;

-- Q6. Origin airport comparison
SELECT
    origin,
    COUNT(*)                                                        AS flights,
    ROUND(AVG(CASE WHEN cancelled = 0 THEN dep_delay END), 2)       AS avg_dep_delay_min,
    ROUND(100.0 * SUM(cancelled) / COUNT(*), 2)                     AS cancellation_rate_pct
FROM flights_clean
GROUP BY origin
ORDER BY avg_dep_delay_min DESC;

-- Q7. Weather impact: departure delay by visibility and precipitation band
SELECT
    CASE WHEN visib < 2 THEN 'Low (<2 mi)'
         WHEN visib < 5 THEN 'Medium (2-5 mi)'
         ELSE 'Good (>=5 mi)' END                                   AS visibility_band,
    CASE WHEN precip > 0 THEN 'Rain/Snow' ELSE 'Dry' END            AS precip_band,
    COUNT(*)                                                        AS flights,
    ROUND(AVG(dep_delay), 2)                                        AS avg_dep_delay_min
FROM flights_clean
WHERE cancelled = 0 AND visib IS NOT NULL
GROUP BY visibility_band, precip_band
ORDER BY avg_dep_delay_min DESC;

-- Q8. Time recovered in the air: do pilots make up departure delay?
SELECT
    c.name                                                          AS airline,
    ROUND(AVG(f.dep_delay - f.arr_delay), 2)                        AS avg_minutes_recovered_in_air
FROM flights_clean f
JOIN airlines c ON c.carrier = f.carrier
WHERE f.cancelled = 0 AND f.dep_delay > 15
GROUP BY c.name
HAVING COUNT(*) >= 500
ORDER BY avg_minutes_recovered_in_air DESC;
