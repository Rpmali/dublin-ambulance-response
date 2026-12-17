# Dublin ambulance response times — findings (2025)

## Question
How quickly does Dublin Fire Brigade reach life-threatening ambulance calls,
and where and when does it miss the national target? 83,233 incidents,
1 Jan–31 Dec 2025 (Smart Dublin / Dublin City Council, CC-BY).

## Main findings
- **Echo** (cardiac/respiratory arrest): median 11.1 min, 78.4% within 18:59
  patient-experienced (80.0% official-clock approximation vs the 2025 HSE
  target of 75%).
- **Delta** (other life-threatening): median 24.2 min, 90th percentile
  90.1 min, 38.4% within 18:59 (45.6% official-clock approximation vs the
  45% target). The service clears the national bar; Delta patients still
  typically wait over 24 minutes.

## Where the time goes
Queue (call → vehicle ordered) is the Delta problem: median 9.9 min,
90th percentile 74.7 min, versus 3.0 min for Echo. Delta calls that miss
18:59 have a median queue of 24.8 min (vs 4.5 min for calls that make it)
and median travel of 12.0 min (vs 5.8). Turnout is ~1.2 min.

## Where and when it misses
Delta within 18:59 by station area of incident: Skerries 11.6%,
Balbriggan 15.5%, Swords 27.3%, Tallaght 30.2% (largest volume), versus
Tara Street 49.8% and North Strand 48.1%. Evenings trough at 18:00–20:00
(25.6–28.5%, median queues 20.6–25.7 min) versus 70.2% at 04:00.
December was worst (Delta 32.6%); March best (42.6%).

## Method, validation, recommendations
See [method.md](method.md). In brief: response = IA − TOC with midnight
timeline reconstruction; primary denominator is valid response times with
an all-incidents sensitivity (Echo 69.3% / Delta 33.4%) for the 12.6%
missing IA times; official-clock approximation (PHECC STN001 clock-start
allowances, 60s/180s — see method.md for sources) is consistent with
HSE-published 2025 figures (Dublin & North East 80%/50%, national 72%/45%).
Recommendations: fix the evening Delta queue, treat the north-county
station areas as travel-time geography, and fix IA capture.
