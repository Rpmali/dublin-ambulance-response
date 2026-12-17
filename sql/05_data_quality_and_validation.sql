-- 05_data_quality_and_validation.sql
-- A) Completeness by station area: how much of the KPI denominator is missing?
SELECT station_area, COUNT(*) AS incidents,
  ROUND(100 * COUNTIF(missing_ia) / COUNT(*), 1) AS missing_ia_pct,
  ROUND(100 * COUNTIF(invalid_toc) / COUNT(*), 1) AS invalid_toc_pct,
  ROUND(100 * COUNT(response_sec) / COUNT(*), 1) AS valid_response_pct
FROM dfb.clean_2025 GROUP BY station_area ORDER BY missing_ia_pct DESC;

-- B) Method check against HSE-published 2025 figures (see docs/method.md):
--    national Echo 72% / Delta 45%; Dublin & North East Echo 80% / Delta 50%.
--    This DFB-only, official-clock-approximation query should land near
--    Echo 80.0% and Delta 45.6% if the reconstruction is sound.
SELECT criticality_name,
  ROUND(100 * COUNTIF(response_official_approx_sec <= 1139) / COUNT(response_official_approx_sec), 1) AS dfb_official_clock_approx_pct
FROM dfb.clean_2025 WHERE criticality IN ('E', 'D')
GROUP BY criticality_name;
