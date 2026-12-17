# CV entry (paste-ready — add the GitHub link once the repo is public)

**Dublin ambulance response-time analysis** | github.com/Rpmali/dublin-ambulance-response | Dec 2026

- Analysed 83,233 Dublin Fire Brigade ambulance incidents (2025 open data) in Python (pandas), with matching BigQuery SQL, reconstructing incident timelines from time-of-day timestamps and measuring Echo/Delta response against the 2025 HSE targets (75%/45% within 18:59).
- Found Delta patients wait a median 24.2 minutes (38.4% within 18:59) driven by a 9.9-minute median dispatch queue that exceeds 20 minutes on evenings, with Skerries/Balbriggan below 16% within target; validated the method against HSE-published figures using PHECC clock-start allowances (Echo 80.0% / Delta 45.6% approximation vs 80%/50% Dublin & North East).
- Built a four-section dashboard, summary tables and a findings report with three operational recommendations; documented missing-arrival-time bias (12.6%) with sensitivity denominators instead of hiding it.

Skills line: change "Looker Studio" to "Looker Studio (Data Studio)" if you
also publish the Data Studio version.

# LinkedIn Projects entry
Title: Dublin ambulance response-time analysis (2025)
Description: End-to-end analysis of 83,233 Dublin Fire Brigade ambulance
incidents: SQL timeline reconstruction, Echo/Delta KPI vs 2025 HSE targets,
station-area and evening-queue findings, validation against HSE-published
figures, dashboard + findings report. Link: [GitHub repo]

# LinkedIn post (one finding)
Delta ambulance patients in Dublin wait a median 24 minutes — and the delay
is mostly before a vehicle is even ordered. I analysed all 83,233 Dublin
Fire Brigade ambulance incidents from 2025: Echo (cardiac arrest) calls are
protected (80% within 18:59 on the official-clock basis), but the median
Delta dispatch queue is 9.9 minutes and passes 20 minutes on evenings.
Full analysis, SQL and dashboard: [link] #DataAnalytics #Dublin #OpenData

# 2-minute video script
0:00 Question: how fast does Dublin Fire Brigade reach life-threatening calls?
0:20 Data + method in one line: 83,233 incidents, IA minus TOC, midnight
     reconstruction, missing-IA sensitivity.
0:45 Key finding: Delta median 24.2 min; queue 9.9 min median, 25.7 min at
     18:00; Skerries/Balbriggan under 16% within 18:59.
1:20 Dashboard tour: overview → station areas → time patterns → method page.
1:45 Validation + recommendation: matches HSE-published figures; fix the
     evening queue and IA capture. Link in description.
