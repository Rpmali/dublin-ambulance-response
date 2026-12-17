#!/usr/bin/env python3
"""Build index.html (dashboard) and docs/findings.pdf from outputs/ + images/."""
from pathlib import Path
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
st = pd.read_csv(ROOT / "outputs/03_station_area_kpi.csv")
rows = ""
for _, r in st.sort_values(["criticality", "pct_within_1859_valid"]).iterrows():
    rows += (f"<tr><td>{r.station_area}</td><td>{r.criticality}</td>"
             f"<td>{int(r.incidents):,}</td><td>{int(r.valid_response):,}</td>"
             f"<td>{r.median_response_min}</td><td>{r.p90_response_min}</td>"
             f"<td>{r.pct_within_1859_valid}%</td><td>{r.missing_ia_pct}%</td></tr>\n")

html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dublin ambulance response times 2025 — dashboard</title>
<style>body{{font-family:system-ui,-apple-system,Segoe UI,sans-serif;margin:0;background:#f4f6f9;color:#16283c}}
header{{background:#14365e;color:#fff;padding:28px 5vw}}header p{{opacity:.85;max-width:900px}}
main{{padding:20px 5vw 40px;max-width:1100px;margin:auto}}section{{background:#fff;border-radius:12px;padding:20px;margin:18px 0;box-shadow:0 1px 4px #0001}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}}
.card{{background:#eef3f8;border-radius:10px;padding:16px}}.card b{{font-size:28px;display:block;color:#14365e}}
img{{width:100%;height:auto}}table{{width:100%;border-collapse:collapse;font-size:14px}}
th,td{{padding:7px 8px;border-bottom:1px solid #e6e9ee;text-align:right}}
th:first-child,td:first-child,th:nth-child(2),td:nth-child(2){{text-align:left}}
footer{{color:#5a6b7d;font-size:13px;padding:0 5vw 30px;max-width:1100px;margin:auto}}a{{color:#0e7c7b}}</style></head><body>
<header><h1>Dublin ambulance response times, 2025</h1>
<p>How quickly does Dublin Fire Brigade reach life-threatening calls, and where and when does it miss the national target?
83,233 incidents · Echo = cardiac/respiratory arrest · Delta = other life-threatening · Response = in attendance − call received.</p></header>
<main>
<section><h2>1 · Overview — is the target met?</h2><div class="cards">
<div class="card"><b>83,233</b>incidents in 2025</div>
<div class="card"><b>78.4%</b>Echo within 18:59 (patient-experienced; 80.0% official-clock approx. vs 75% target)</div>
<div class="card"><b>38.4%</b>Delta within 18:59 (45.6% official-clock approx. vs 45% target)</div>
<div class="card"><b>24.2 min</b>Delta median response (Echo 11.1 min)</div></div>
<img src="images/01_monthly_kpi.svg" alt="Monthly Echo and Delta KPI">
<img src="images/05_segment_decomposition.svg" alt="Queue, turnout and travel decomposition">
<p>The Delta delay is mostly the queue before a vehicle is ordered (median 9.9 min, 90th percentile 74.7 min), not turnout (~1.2 min).</p></section>
<section><h2>2 · Station areas — where does it miss?</h2>
<img src="images/02_station_area_kpi.svg" alt="KPI by station area">
<table><tr><th>Station area (incident)</th><th>Criticality</th><th>Incidents</th><th>Valid</th><th>Median min</th><th>P90 min</th><th>Within 18:59</th><th>Missing IA</th></tr>
{rows}</table>
<p>Station area is where the incident occurred, not necessarily the responding crew's station. Small-n caution: Dun Laoghaire, Skerries/Balbriggan Echo.</p></section>
<section><h2>3 · Time patterns — when does it miss?</h2>
<img src="images/04_hourly_volume_kpi.svg" alt="Hourly volume and KPI">
<img src="images/03_delta_heatmap.svg" alt="Delta median response heatmap">
<p>Delta troughs at 18:00–20:00 (25.6–28.5% within 18:59, median queue 20.6–25.7 min) versus 70.2% at 04:00. December was the worst month (32.6%).</p></section>
<section><h2>4 · Method &amp; data quality — can you trust it?</h2>
<img src="images/07_validation_vs_hse.svg" alt="Validation against HSE figures">
<img src="images/06_data_quality.svg" alt="Missing IA by station area">
<p>12.6% of incidents have no arrival (IA) time, so the headline KPI uses valid response times, with an all-incidents sensitivity of Echo 69.3% / Delta 33.4%.
The official clock starts after call verification/triage (PHECC STN001 allowances: 60s Echo / 180s Delta; actual verification time is not in open data); approximating it gives 80.0% / 45.6%, close to HSE-published
Dublin &amp; North East 80% / 50% and national 72% / 45%. Full method in <a href="docs/method.md">docs/method.md</a>.</p></section>
</main><footer>Data: Dublin City Council / Smart Dublin (CC-BY). Targets: HSE National Service Plan 2025 (Echo 75%, Delta 45% within 18:59, national aggregate).
Updated when new data is published. Analysis by Rupesh Mali.</footer></body></html>"""
(ROOT / "index.html").write_text(html)

# ---- findings.pdf (2 pages) ----
def text_page(pdf, title, blocks):
    fig = plt.figure(figsize=(8.27, 11.69)); fig.patch.set_facecolor("white")
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.text(0.07, 0.95, title, fontsize=17, weight="bold", color="#14365e", va="top")
    y = 0.905
    for heading, body in blocks:
        if heading:
            ax.text(0.07, y, heading, fontsize=11.5, weight="bold", color="#0e7c7b", va="top"); y -= 0.028
        for para in body:
            wrapped = "\n".join(textwrap.wrap(para, 98))
            ax.text(0.07, y, wrapped, fontsize=9.8, va="top", linespacing=1.45)
            y -= 0.021 * (wrapped.count("\n") + 1) + 0.012
        y -= 0.008
    pdf.savefig(fig); plt.close(fig)

with PdfPages(ROOT / "docs/findings.pdf") as pdf:
    text_page(pdf, "Dublin ambulance response times — findings (2025)", [
        ("Question", ["How quickly does Dublin Fire Brigade reach life-threatening ambulance calls, and where and when does it miss the national target? 83,233 incidents, 1 Jan–31 Dec 2025 (Smart Dublin / Dublin City Council, CC-BY)."]),
        ("Headline", [
            "Echo (cardiac/respiratory arrest): median 11.1 min, 78.4% within 18:59 patient-experienced (80.0% official-clock approximation vs the 2025 HSE target of 75%).",
            "Delta (other life-threatening): median 24.2 min, 90th percentile 90.1 min, 38.4% within 18:59 (45.6% official-clock approximation vs the 45% target). The service clears the national bar; Delta patients still typically wait over 24 minutes."]),
        ("Where the time goes", [
            "Queue (call → vehicle ordered) is the Delta problem: median 9.9 min, 90th percentile 74.7 min, versus 3.0 min for Echo. Delta calls that miss 18:59 have a median queue of 24.8 min (vs 4.5 min for calls that make it) and median travel of 12.0 min (vs 5.8). Turnout is ~1.2 min and is not the constraint."]),
        ("Where and when it misses", [
            "Station area of incident, Delta within 18:59: Skerries 11.6%, Balbriggan 15.5%, Swords 27.3%, Tallaght 30.2% (largest volume), versus Tara Street 49.8% and North Strand 48.1%. Outer areas are a travel-time problem (median travel 18–19 min in Skerries/Balbriggan vs 5.8 in Tara Street).",
            "Evenings trough: Delta 25.6–28.5% within target at 18:00–20:00 with median queues of 20.6–25.7 min, versus 70.2% at 04:00. December was worst (Delta 32.6%, median queue 15.0 min); March best (42.6%)."]),
    ])
    text_page(pdf, "Method, validation and recommendations", [
        ("Method in brief", [
            "Response = IA (in attendance) − TOC (call received). Timestamps are time-of-day only, so timelines are reconstructed anchored on ORD, rolling past midnight; TOC is taken as the previous evening only when the implied queue is ≤4 hours, otherwise invalid (0.8% excluded). Primary KPI denominator is valid response times (Echo 1,807/2,044; Delta 34,789/40,052).",
            "12.6% of incidents have no IA time. Counting all missing/invalid as misses gives Echo 69.3% / Delta 33.4% — reported as a sensitivity, because missing IA mixes stood-down calls with unrecorded arrivals (a third still have leaving-scene times)."]),
        ("Targets and validation", [
            "The quoted '80% within 18:59' is the HIQA-era standard. 2025 HSE National Service Plan targets are Echo 75% and Delta 45% within 18:59 (national aggregates). PHECC STN001 sets clock-start allowances of 60s (cardiac/respiratory arrest) and 180s (other); actual verification time is absent from open data, so approximating with those allowances gives DFB Echo 80.0% / Delta 45.6%, against HSE-published 2025 Dublin & North East 80%/50% and national 72%/45%. DFB is run by Dublin City Council, part-funded by the HSE with no SLA, and the region is wider than DFB, so this is a plausibility check, not an exact reconciliation. Sources linked in README."]),
        ("Recommendations", [
            "1. Attack the evening Delta queue (17:00–23:00 cover/dispatch capacity), not turnout.",
            "2. Treat Skerries/Balbriggan/Swords as travel-time geography: dynamic deployment / first-responder cover, reported separately.",
            "3. Fix IA capture (12.6% missing; 16.0% Tara Street area) and publish the missing rate beside the KPI monthly."]),
        ("Sources", [
            "Smart Dublin / Dublin City Council DFB incident data (CC-BY); data.gov.ie field definitions; HSE parliamentary-question responses 2025–26 (targets and published performance); HIQA pre-hospital KPI report (2012); PHECC dispatch standard. Code, SQL, tables and dashboard are in the GitHub repo. Updated when new data is published."]),
    ])
print("index.html and docs/findings.pdf written")
