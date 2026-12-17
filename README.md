# Dublin ambulance response times: how quickly does Dublin Fire Brigade reach life-threatening calls?

**83,233 Dublin Fire Brigade ambulance incidents from 2025, analysed end to end in Python (pandas), with matching BigQuery SQL — cleaning, KPI validation against HSE-published figures, station-area and time-pattern analysis, and a dashboard.**

![Monthly KPI](images/01_monthly_kpi.svg)

## Headline findings

1. **Echo (cardiac/respiratory arrest) is protected; Delta is not.** Patients experienced a median response of **11.1 minutes for Echo** (78.4% within 18:59) versus **24.2 minutes for Delta** (38.4% within 18:59, 90th percentile 90.1 minutes). On the official-clock approximation (PHECC clock-start allowances, see Method), Echo is **80.0%** against the 2025 HSE target of 75%, and Delta is **45.6%** against its 45% target — so the service clears the national bar while Delta patients still typically wait over 24 minutes from call to arrival.
2. **The delay is mostly before a vehicle is even ordered, not driving.** The median queue (call → vehicle ordered) is **9.9 minutes for Delta** (90th percentile 74.7 minutes) versus 3.0 minutes for Echo. For Delta calls that miss 18:59, the median queue is 24.8 minutes, versus 4.5 minutes for calls that make it. Turnout (ordered → mobile) is ~1.2 minutes and is not the problem.
3. **Evenings and the outer station areas miss most.** Delta performance troughs at 18:00–20:00 (25.6–28.5% within 18:59, median queue 20.6–25.7 minutes) versus 70.2% at 04:00. By station area of the incident, Delta within-target rates range from **11.6% in Skerries and 15.5% in Balbriggan** (median travel ~18–19 minutes) and 30.2% in high-volume Tallaght, to 49.8% in Tara Street. December was the worst month (Delta 32.6%, median queue 15.0 minutes).

![Station areas](images/02_station_area_kpi.svg)
![Where the time goes](images/05_segment_decomposition.svg)

## Dashboard

Live dashboard: https://rpmali.github.io/dublin-ambulance-response/ (source: [`index.html`](index.html)) — four sections mirroring the analysis: Overview, Station areas, Time patterns, Method & data quality. `outputs/dashboard_data_echo_delta_part1.csv … part3.csv (split for GitHub upload limits; concatenate or regenerate with analysis/run_analysis.py)` is the clean Echo/Delta extract for rebuilding the same views in Looker Studio (Data Studio); see `docs/dashboard_guide.md`.

## Method (the part that makes the numbers trustworthy)

- **Data:** DFB ambulance incidents 2025, Smart Dublin / Dublin City Council (CC-BY), one row per incident, 1 Jan–31 Dec 2025, 14 station areas. Criticality E/D/C/B/A/O = Echo/Delta/Charlie/Bravo/Alpha/Omega.
- **Response time (patient-experienced):** IA (first vehicle in attendance) − TOC (call received in control). Source timestamps are time-of-day only, so timelines are reconstructed anchored on ORD, rolling MOB/IA past midnight and taking TOC as the previous evening only when the implied queue is ≤ 4 hours; otherwise TOC is invalid and excluded (0.8% of incidents). Full rules in [`docs/method.md`](docs/method.md) and [`sql/01_clean.sql`](sql/01_clean.sql).
- **Denominator:** primary KPI uses incidents with a valid response time (Echo n=1,807 of 2,044; Delta n=34,789 of 40,052). 12.6% of incidents have no IA time; counting every missing/invalid case as a miss (sensitivity) gives Echo 69.3% and Delta 33.4%. Missing IA does not mean "cancelled" — a third of those incidents still have leaving-scene/hospital times.
- **Targets corrected:** the often-quoted "80% within 18:59" is the old HIQA-era standard. The 2025 HSE National Service Plan targets are **75% (Purple/Echo) and 45% (Red/Delta) within 18:59**, as national aggregates.
- **Validation:** the official response clock does not start when the call is received. PHECC's EMS Priority Dispatch Standard (STN001 v5, Table 1) sets the response clock start at 60 seconds for cardiac/respiratory arrest and 180 seconds for all other incidents, to allow call verification/triage; the actual verification time per incident is not in the open data. Subtracting those standard allowances from patient-experienced response gives **Echo 80.0% / Delta 45.6%** for DFB — against HSE-published 2025 figures of [80% / 50% for Dublin & North East](https://about.hse.ie/api/v2/download-file/file_based_publications/PQ_68558-25_-_Cathy_Bennett.pdf) and [72% / 45% nationally](http://about.hse.ie/api/v2/download-file/file_based_publications/PQ_75141-25_-_Ken_OFlynn.pdf). DFB is run by Dublin City Council and part-funded by the HSE (€9.18m/year contribution), with [no SLA or MoU in place](https://about.hse.ie/api/v2/download-file/file_based_publications/PQ_12779-26_-_Barry_Heneghan.pdf), and the regional figure covers a wider area than DFB, so this is a plausibility check, not an exact reconciliation.

![Validation](images/07_validation_vs_hse.svg)
![Data quality](images/06_data_quality.svg)

## Recommendations

1. **Attack the evening Delta queue, not turnout.** Roster/cover and dispatch capacity for 17:00–23:00, when the median Delta queue exceeds 20 minutes, would move the KPI more than any driving-time intervention.
2. **Treat Skerries/Balbriggan/Swords as a travel-time problem** (median travel 12–19 minutes vs 5.8 in Tara Street): dynamic deployment / first-responder cover in the north county, and report these areas separately so city-centre performance does not mask them.
3. **Fix IA capture:** 12.6% missing arrival times (16.0% in Tara Street area) is too high for a life-critical KPI; publish the missing rate alongside the KPI every month.

## Reproduce it

```bash
# 1. Download the source CSV into data/raw/ (link in docs/data_dictionary.md)
# 2. Python (pandas + matplotlib):
python analysis/run_analysis.py     # writes outputs/*.csv and images/*.svg (and .png locally)
# 3. Matching BigQuery SQL: upload the CSV as dfb.raw_2025, then run sql/01..05 in order.
#    Every number in this repo was produced by the Python script; the SQL
#    mirrors the same logic but was not run in BigQuery for these results.
```

## Repo map

```
sql/        matching BigQuery cleaning + KPI, station, time-pattern and validation queries
analysis/   run_analysis.py — Python (pandas) that produced every number here
outputs/    summary tables (CSV), headline_metrics.json, clean extracts
images/     charts used in the README, dashboard and findings report
docs/       method.md, data_dictionary.md, dashboard_guide.md, findings.md, cv_linkedin_video.md
index.html  four-section dashboard (GitHub Pages entry point)
```

## Sources & licence

- Incident data: Dublin City Council / Smart Dublin, *DFB Fire and Ambulance Incident Data* (CC-BY) — https://data.smartdublin.ie/dataset/fire-brigade-and-ambulance
- Field definitions: data.gov.ie dataset page — https://data.gov.ie/dataset/fire-brigade-and-ambulance
- 2025 targets & national performance (Echo 72% / Delta 45%): [HSE reply to PQ 75139-42/25, 27 Jan 2026](http://about.hse.ie/api/v2/download-file/file_based_publications/PQ_75141-25_-_Ken_OFlynn.pdf)
- Dublin & North East 2025 performance (Echo 80% / Delta 50%): [HSE reply to PQ 68558-59/25, 18 Dec 2025](https://about.hse.ie/api/v2/download-file/file_based_publications/PQ_68558-25_-_Cathy_Bennett.pdf)
- DFB governance/funding (no SLA/MoU): [HSE reply to PQ 12779-80/26, 3 Mar 2026](https://about.hse.ie/api/v2/download-file/file_based_publications/PQ_12779-26_-_Barry_Heneghan.pdf); HSE contribution €9.18m/year: [Dublin City Council audit report 2025](https://www.dublincity.ie/sites/default/files/2026-10/final-dublin-city-council-audit-report-2025.pdf)
- Clock-start allowances (60s cardiac/respiratory arrest, 180s other): [PHECC STN001 EMS Priority Dispatch Standard v5 (2020), Table 1](https://www.phecit.ie/Custom/BSIDocumentSelector/Pages/DocumentViewer.aspx?id=oGsVrspmiT0dOhDFFXZvIz0q5GYO7igwzB6buxHEgeAv3r3L0PQskx1Ab43WhchLRSYLXxHFWCQ%252bU%252bfXr3M4pYkdSOVm%252fwnYZE57yAMym6f%252f7VSgXZUbiAUtZRweGc9SSLXIpskgskhwOEQNjl20sDNE%252btLRx9%252fdfBg41p3E4zM%253d)
- Earlier standard: HIQA, *Pre-hospital Emergency Care KPIs for Emergency Response Times* (2012) — source of the old 80% figure

Updated when new data is published — the 2025 file is a one-off annual release, not a live feed.

*By Rupesh Mali — data analyst, Dublin.*
