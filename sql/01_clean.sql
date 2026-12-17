-- 01_clean.sql  (BigQuery)
-- Raw table: upload dfb-ambulance-incidents-2025.csv as dfb.raw_2025
-- (all columns STRING). Timestamps are time-of-day only, so the timeline
-- is reconstructed anchored on ORD; MOB/IA roll forward past midnight,
-- and TOC is taken as the previous evening only when the implied queue
-- is <= 4 hours. Otherwise TOC is invalid and response_sec is NULL.
CREATE OR REPLACE TABLE dfb.clean_2025 AS
WITH secs AS (
  SELECT
    CAST(ID AS INT64) AS incident_id,
    PARSE_DATE('%d/%m/%Y', Date) AS incident_date,
    REPLACE(`Stat IDS with Stn Name DUB_Station Area`, ' Fire Station', '') AS station_area,
    criticality,
    CASE criticality WHEN 'E' THEN 'Echo' WHEN 'D' THEN 'Delta'
      WHEN 'C' THEN 'Charlie' WHEN 'B' THEN 'Bravo'
      WHEN 'A' THEN 'Alpha' WHEN 'O' THEN 'Omega' END AS criticality_name,
    TIME_DIFF(SAFE.PARSE_TIME('%H:%M:%S', TOC), TIME '00:00:00', SECOND) AS toc_s,
    TIME_DIFF(SAFE.PARSE_TIME('%H:%M:%S', ORD), TIME '00:00:00', SECOND) AS ord_s,
    TIME_DIFF(SAFE.PARSE_TIME('%H:%M:%S', MOB), TIME '00:00:00', SECOND) AS mob_s,
    TIME_DIFF(SAFE.PARSE_TIME('%H:%M:%S', IA),  TIME '00:00:00', SECOND) AS ia_s
  FROM dfb.raw_2025
),
rebuilt AS (
  SELECT *,
    CASE WHEN toc_s <= ord_s THEN toc_s
         WHEN ord_s + 86400 - toc_s <= 14400 THEN toc_s - 86400 END AS toc_r,
    CASE WHEN mob_s < ord_s THEN mob_s + 86400 ELSE mob_s END AS mob_r
  FROM secs
),
timed AS (
  SELECT *,
    CASE WHEN ia_s < COALESCE(mob_r, ord_s) THEN ia_s + 86400 ELSE ia_s END AS ia_r
  FROM rebuilt
)
SELECT
  incident_id, incident_date, station_area, criticality, criticality_name,
  ord_s - toc_r AS queue_sec,          -- call received -> vehicle ordered
  mob_r - ord_s AS turnout_sec,        -- ordered -> mobile
  ia_r - mob_r AS travel_sec,          -- mobile -> in attendance
  CASE WHEN ia_r - toc_r BETWEEN 0 AND 21600 THEN ia_r - toc_r END AS response_sec,
  CASE WHEN ia_r - toc_r BETWEEN 0 AND 21600
       THEN ia_r - toc_r - IF(criticality = 'E', 60, 180) END AS response_official_approx_sec,
  ia_s IS NULL AS missing_ia,
  toc_r IS NULL AS invalid_toc
FROM timed;
