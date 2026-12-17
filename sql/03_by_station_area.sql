-- 03_by_station_area.sql  Station area = area of the incident,
-- not necessarily the station the responding crew came from.
SELECT
  station_area, criticality_name,
  COUNT(*) AS incidents,
  COUNT(response_sec) AS valid_response,
  ROUND(100 * COUNTIF(missing_ia) / COUNT(*), 1) AS missing_ia_pct,
  ROUND(APPROX_QUANTILES(response_sec, 100)[OFFSET(50)] / 60, 1) AS median_response_min,
  ROUND(APPROX_QUANTILES(response_sec, 100)[OFFSET(90)] / 60, 1) AS p90_response_min,
  ROUND(100 * COUNTIF(response_sec <= 1139) / COUNT(response_sec), 1) AS pct_within_1859,
  ROUND(APPROX_QUANTILES(queue_sec, 100)[OFFSET(50)] / 60, 1) AS median_queue_min,
  ROUND(APPROX_QUANTILES(travel_sec, 100)[OFFSET(50)] / 60, 1) AS median_travel_min
FROM dfb.clean_2025
WHERE criticality IN ('E', 'D')
GROUP BY station_area, criticality_name
ORDER BY criticality_name, pct_within_1859;
