# Data dictionary

Source: Smart Dublin / Dublin City Council, *DFB Fire and Ambulance
Incident Data*, resource "DFB Ambulance Incidents Activity 2025" (CC-BY).
Download: https://data.smartdublin.ie/dataset/19a0948f-9505-49db-b399-226a8bcc1493/resource/05fef549-4106-4636-bfa8-b3c963d1e25b/download/dfb-ambulance-incidents-2025.csv
Dataset page: https://data.smartdublin.ie/dataset/fire-brigade-and-ambulance

| Field | Meaning | Blank in 2025 file |
|---|---|---|
| ID | Incident identifier (unique) | 0% |
| Date | Incident date (dd/mm/yyyy), 01/01/2025–31/12/2025 | 0% |
| Stat IDS with Stn Name DUB_Station Area | Station area of the incident (14 areas) | 0% |
| criticality | E Echo, D Delta, C Charlie, B Bravo, A Alpha, O Omega | 0% |
| TOC | Time call received in control centre | 0% |
| ORD | Time first vehicle ordered/mobilised | 0% |
| MOB | Time first vehicle mobile | 1.6% |
| IA | Time first vehicle in attendance at scene | 12.6% |
| LS | Leaving scene (first ambulance departs for hospital) | 34.9% |
| AH | Arrival at hospital | 33.3% |
| MAV | Mobile and available again | 7.2% |
| CD | Incident closure / last vehicle back | 0% |

Derived fields (clean_incidents.csv): queue_sec, turnout_sec, travel_sec,
response_sec, response_official_approx_sec, within_target,
within_official_approx, missing_ia, toc_invalid, response_valid,
month, weekday, hour (TOC hour). See docs/method.md for reconstruction rules.
