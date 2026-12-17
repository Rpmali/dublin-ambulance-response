-- 04_time_patterns.sql  Monthly trend and hour-of-call pattern.
SELECT
  FORMAT_DATE('%Y-%m', incident_date) AS month,
  criticality_name,
  COUNT(*) AS incidents,
  COUNT(response_sec) AS valid_response,
  ROUND(100 * COUNTIF(response_sec <= 1139) / COUNT(response_sec), 1) AS pct_within_1859,
  ROUND(APPROX_QUANTILES(response_sec, 100)[OFFSET(50)] / 60, 1) AS median_response_min,
  ROUND(APPROX_QUANTILES(queue_sec, 100)[OFFSET(50)] / 60, 1) AS median_queue_min
FROM dfb.clean_2025
WHERE criticality IN ('E', 'D')
GROUP BY month, criticality_name
ORDER BY month, criticality_name;
-- Hour-of-call version: replace FORMAT_DATE(...) with the TOC hour
-- (kept in outputs/04_hourly_kpi.csv from the Python run).
