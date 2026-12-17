# Method and data quality

## Question
How quickly does Dublin Fire Brigade (DFB) reach life-threatening (Echo/Delta)
ambulance calls, and where and when does it miss the national target?

## Definitions
- **TOC** call received in control · **ORD** first vehicle ordered ·
  **MOB** first vehicle mobile · **IA** first vehicle in attendance ·
  **LS** leaving scene · **AH** at hospital · **MAV** mobile and available ·
  **CD** incident closed. (data.gov.ie field definitions)
- **Queue** = ORD − TOC · **Turnout** = MOB − ORD · **Travel** = IA − MOB ·
  **Response (patient-experienced)** = IA − TOC.
- **Station area** is the area of the incident, not necessarily the station
  the responding crew came from. Read station results as geography, not crew
  performance. Source spelling "Rathfarnharm" is kept as published.

## Timestamp reconstruction (the main cleaning decision)
Timestamps are time-of-day only. Anchoring on ORD:
1. MOB rolls +24h if it is before ORD; IA rolls +24h if before MOB/ORD
   (genuine midnight arrivals, e.g. TOC 23:48 → IA 00:05).
2. TOC is same-day if TOC ≤ ORD. If TOC > ORD but ORD + 24h − TOC ≤ 4h,
   TOC is the previous evening (call taken late, vehicle ordered after
   midnight; 3,767 incidents, TOC hours 20:00–23:59, ORD 00:00–03:59).
3. Otherwise TOC is invalid (682 incidents, 0.8%): it sits hours after the
   vehicle was ordered/arrived, so it cannot be call-receipt time.
   These incidents are excluded from response KPIs and counted in DQ.
4. Valid response: IA present, TOC valid, 0 ≤ IA − TOC ≤ 6h.
   Sensitivity: capping the previous-evening queue at 2h instead of 4h
   moves Delta from 38.4% to 38.7% within target — immaterial.

## Denominators — read this before quoting the KPI
- Primary: valid response times only (Echo 1,807/2,044; Delta 34,789/40,052).
- Sensitivity: all incidents, missing/invalid counted as not within target
  (Echo 69.3%, Delta 33.4%). The truth for "all calls" lies between, because
  missing IA (12.6% overall; Echo 11.3%, Delta 12.5%) mixes stood-down calls
  with arrivals that were never button-pressed: 32.5% of missing-IA incidents
  still have a leaving-scene time and 35.8% a hospital-arrival time.
- Worked example (incident 2, Finglas, Bravo): TOC 00:06, ORD 00:28,
  MOB 00:30, no IA/LS/AH, MAV 00:31 — available again 1m19s after moving.
  Most consistent with being stood down before arrival. It should not count
  in an 18:59 denominator, but it must appear in the missing-IA rate.

## Targets and the official clock
- The "80% within 18:59" figure is the HIQA-era standard (2012 KPIs;
  still quoted in a 2014 Oireachtas answer). The 2025 HSE National Service
  Plan targets are Purple/Echo 75% and Red/Delta 45% within 18:59,
  national aggregates, not local targets.
- The official clock does not start when the call is received. PHECC
  STN001 EMS Priority Dispatch Standard v5 (2020), Table 1, sets the
  response clock start at 60 seconds for cardiac/respiratory arrest and
  180 seconds for all other incidents, allowing for call
  verification/triage: https://www.phecit.ie/Custom/BSIDocumentSelector/Pages/DocumentViewer.aspx?id=oGsVrspmiT0dOhDFFXZvIz0q5GYO7igwzB6buxHEgeAv3r3L0PQskx1Ab43WhchLRSYLXxHFWCQ%252bU%252bfXr3M4pYkdSOVm%252fwnYZE57yAMym6f%252f7VSgXZUbiAUtZRweGc9SSLXIpskgskhwOEQNjl20sDNE%252btLRx9%252fdfBg41p3E4zM%253d
  Actual verification time per incident is not in the open data, so
  IA − (TOC + standard allowance) is an approximation used only for
  validation, not a replica of the official KPI.
- Validation: approximation gives DFB Echo 80.0%, Delta 45.6%.
  HSE-published 2025: national 72%/45% (http://about.hse.ie/api/v2/download-file/file_based_publications/PQ_75141-25_-_Ken_OFlynn.pdf),
  Dublin & North East 80%/50% (https://about.hse.ie/api/v2/download-file/file_based_publications/PQ_68558-25_-_Cathy_Bennett.pdf).
  DFB is run by Dublin City Council and part-funded by the HSE
  (€9.18m/year; https://www.dublincity.ie/sites/default/files/2026-10/final-dublin-city-council-audit-report-2025.pdf), with no SLA or MoU in place (https://about.hse.ie/api/v2/download-file/file_based_publications/PQ_12779-26_-_Barry_Heneghan.pdf), and the
  regional figure includes National Ambulance Service area beyond DFB,
  so exact agreement is not expected; closeness supports the method.
- Tooling honesty: every number here was produced by
  analysis/run_analysis.py (Python/pandas). sql/ contains matching
  BigQuery SQL implementing the same rules; it was not run in BigQuery
  to produce these results.

## Limitations
- Final recorded criticality only; a call upgraded/downgraded mid-incident
  is counted at its final category.
- No location finer than station area, no vehicle/crew ID, no outcome data:
  this measures response time, not clinical effectiveness.
- Small-n caution: Dun Laoghaire (Delta n=128 valid), Skerries/Balbriggan
  Echo (n=27 each). Percentages there have wide confidence intervals.
- One year (2025) only; December effects may be seasonal or one-off.
