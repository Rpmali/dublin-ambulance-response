# Dublin ambulance response times: how quickly does Dublin Fire Brigade reach life-threatening calls?

**83,233 Dublin Fire Brigade ambulance incidents from 2025, analysed end to end — SQL cleaning, KPI validation against HSE-published figures, station-area and time-pattern analysis, and a dashboard.**

![Monthly KPI](images/01_monthly_kpi.svg)

## Headline findings

1. **Echo (cardiac/respiratory arrest) is protected; Delta is not.** Patients experienced a median response of **11.1 minutes for Echo** (78.4% within 18:59) versus **24.2 minutes for Delta** (38.4% within 18:59, 90th percentile 90.1 minutes). On the official-clock approximation (see Method), Echo is **80.0%** against the 2025 HSE target of 75%, and Delta is **45.6%** against its 45% target — so the service clears the national bar while Delta patients still typically wait over 24 minutes from call to arrival.
2. **The delay is mostly before a vehicle is even ordered, not driving.** The median queue (call → vehicle ordered) is **9.9 minutes for Delta** (90th percentile 74.7 minutes) versus 3.0 minutes for Echo. For Delta calls that miss 18:59, the median queue is 24.8 minutes, versus 4.5 minutes for calls that make it. Turnout (ordered → mobile) is ~1.2 minutes and is not the problem.
3. **Evenings and the outer station areas miss most.** Delta performance troughs at 18:00–20:00 (25.6–28.5% within 18:59, median queue 20.6–25.7 minutes) versus 70.2% at 04:00. By station area of the incident, Delta within-target rates range from **11.6% in Skerries and 15.5% in Balbriggan** (median travel ~18–19 minutes) and 30.2% in high-volume Tallaght, to 49.8% in Tara Street. December was the worst month (Delta 32.6%, median queue 15.0 minutes).

![Station areas](images/02_station_area_kpi.svg)
![Where the time goes](images/05_segment_decomposition.svg)

## Dashboard

Live dashboard: https://rpmali.github.io/dublin-ambulance-response/ (source: [`dashboard.html`](dashboard.html)) — four sections mirroring the analysis: Overview, Station areas, Time patterns, Method & data quality. `outputs/dashboard_data_echo_delta_part1.csv … part3.csv (split for GitHub upload limits; concatenate or regenerate with analysis/run_analysis.py)` is the clean Echo/Delta extract for rebuilding the same views in Looker Studio (Data Studio); see `docs/dashboard_guide.md`.

## Method (the part that makes the numbers trustworthy)

- **Data:** DFB ambulance incidents 2025, Smart Dublin / Dublin City Council (CC-BY), one row per incident, 1 Jan–31 Dec 2025, 14 station areas. Criticality E/D/C/B/A/O = Echo/Delta/Charlie/Bravo/Alpha/Omega.
- **Response time (patient-experienced):** IA (first vehicle in attendance) − TOC (call received in control). Source timestamps are time-of-day only, so timelines are reconstructed anchored on ORD, rolling MOB/IA past midnight and taking TOC as the previous evening only when the implied queue is ≤ 4 hours; otherwise TOC is invalid and excluded (0.8% of incidents). Full rules in [`docs/method.md`](docs/method.md) and [`sql/01_clean.sql`](sql/01_clean.sql).
- **Denominator:** primary KPI uses incidents with a valid response time (Echo n=1,807 of 2,044; Delta n=34,789 of 40,052). 12.6% of incidents have no IA time; counting every missing/invalid case as a miss (sensitivity) gives Echo 69.3% and Delta 33.4%. Missing IA does not mean "cancelled" — a third of those incidents still have leaving-scene/hospital times.
- **Targets corrected:** the often-quoted "80% within 18:59" is the old HIQA-era standard. The 2025 HSE National Service Plan targets are **75% (Purple/Echo) and 45% (Red/Delta) within 18:59**, as national aggregates.
- **Validation:** the official response clock starts at call verification, which is not in the open data. Approximating it with the PHECC clock-start allowance (60s Echo, 180s Delta) gives **Echo 80.0% / Delta 45.6%** for DFB — against HSE-published 2025 figures of 80% / 50% for Dublin & North East and 72% / 45% nationally. DFB is a Dublin City Council service, not HSE-governed, and the regional figure covers a wider area, so this is a plausibility check, not an exact reconciliation — and it passes.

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
python analysis/run_analysis.py     # writes outputs/*.csv and images/*.png
# 3. Or BigQuery: upload the CSV as dfb.raw_2025, then run sql/01..05 in order.
```

## Repo map

```
sql/        BigQuery cleaning + KPI, station, time-pattern and validation queries
analysis/   run_analysis.py — reproducible Python version of the same logic
outputs/    summary tables (CSV), headline_metrics.json, clean extracts
images/     charts used in the README, dashboard and findings report
docs/       method.md, data_dictionary.md, dashboard_guide.md, findings.pdf
dashboard.html  four-section dashboard (GitHub Pages ready)
```

## Sources & licence

- Incident data: Dublin City Council / Smart Dublin, *DFB Fire and Ambulance Incident Data* (CC-BY) — https://data.smartdublin.ie/dataset/fire-brigade-and-ambulance
- Field definitions: data.gov.ie dataset page — https://data.gov.ie/dataset/fire-brigade-and-ambulance
- 2025 targets & published performance: HSE parliamentary-question responses, 2025–2026 (National Service Plan targets; national Echo 72% / Delta 45%; Dublin & North East 80% / 50%)
- KPI clock definition: HIQA, *Pre-hospital Emergency Care KPIs for Emergency Response Times* (2012); PHECC EMS Priority Dispatch Standard (clock-start allowances)

Updated when new data is published — the 2025 file is a one-off annual release, not a live feed.

*By Rupesh Mali — data analyst, Dublin.*
