# Dashboard guide

`dashboard.html` in the repo root is the published dashboard (GitHub Pages).
To rebuild the same four pages in Looker Studio (Data Studio):
1. Upload `outputs/dashboard_data_echo_delta_part*.csv` to Google Sheets / BigQuery
   and connect it as the data source.
2. Calculated fields: `within_pct = AVG(within_target)`,
   `response_min = response_sec / 60`, target lines at 75 (Echo) / 45 (Delta).
3. Page 1 Overview: scorecards (incidents, Echo %, Delta %, median response)
   + monthly line chart from `outputs/02_monthly_kpi.csv`.
4. Page 2 Station areas: sorted bar + table from `outputs/03_station_area_kpi.csv`.
5. Page 3 Time patterns: weekday × hour heatmap (`outputs/05_...csv`) +
   hourly volume/KPI (`outputs/04_hourly_kpi.csv`).
6. Page 4 Method & DQ: missing-IA bar (`outputs/06_...csv`), validation table
   (`outputs/07_validation_vs_hse.csv`), method text from `docs/method.md`.
7. Filters on every page: month, station_area, criticality_name.
   Share as "Anyone with the link can view" and paste the link into the README.
