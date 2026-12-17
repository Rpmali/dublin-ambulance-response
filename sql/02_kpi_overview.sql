-- 02_kpi_overview.sql  Headline Echo/Delta KPI vs the 2025 HSE targets
-- (Purple/Echo 75% and Red/Delta 45% within 18:59, national aggregate).
SELECT
  criticality_name,
  COUNT(*) AS incidents,
  COUNT(response_sec) AS valid_response,
  ROUND(100 * COUNTIF(missing_ia) / COUNT(*), 1) AS missing_ia_pct,
  ROUND(APPROX_QUANTILES(response_sec, 100)[OFFSET(50)] / 60, 1) AS median_response_min,
  ROUND(APPROX_QUANTILES(response_sec, 100)[OFFSET(90)] / 60, 1) AS p90_response_min,
  ROUND(100 * COUNTIF(response_sec <= 1139) / COUNT(response_sec), 1) AS pct_within_1859_patient_experienced,
  ROUND(100 * COUNTIF(response_official_approx_sec <= 1139) / COUNT(response_official_approx_sec), 1) AS pct_within_1859_official_clock_approx,
  ROUND(100 * COUNTIF(response_sec <= 1139) / COUNT(*), 1) AS pct_within_1859_all_incidents_sensitivity
FROM dfb.clean_2025
WHERE criticality IN ('E', 'D')
GROUP BY criticality_name;
