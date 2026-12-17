#!/usr/bin/env python3
"""
Dublin Fire Brigade ambulance response-time analysis (2025).

Input : data/raw/dfb-ambulance-incidents-2025.csv
        (Smart Dublin / Dublin City Council, CC-BY)
Output: outputs/*.csv summary tables, outputs/clean_incidents.csv,
        images/*.svg charts (plus .png locally), outputs/headline_metrics.json

Method in one paragraph
-----------------------
Timestamps in the source are time-of-day only. We reconstruct the incident
timeline anchored on ORD (first vehicle ordered): MOB and IA roll forward
+24h when they fall before the previous stage (midnight arrivals). TOC is
taken as the same day when TOC <= ORD, or the previous evening when
TOC > ORD but the implied queue (ORD + 24h - TOC) is <= 4 hours (a call
taken late at night, vehicle ordered after midnight). Otherwise TOC is
treated as invalid (it sits hours after the vehicle was ordered/arrived,
so it cannot be the call-receipt time) and the incident is excluded from
response-time KPIs but counted in the data-quality table.

Primary KPI denominator = incidents with a valid response time
(IA present, TOC valid, 0 <= IA-TOC <= 6h). A sensitivity denominator
(all Echo/Delta incidents, missing/invalid counted as not within target)
is reported alongside. "Patient-experienced" response = IA - TOC.
"Official-clock approximation" subtracts the PHECC clock-start allowance
(60s cardiac/respiratory arrest, 180s other) for comparison with HSE
published figures; the true official clock starts at call verification,
which is not in the open data, so this is an approximation, not a replica.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/dfb-ambulance-incidents-2025.csv"
OUT = ROOT / "outputs"
IMG = ROOT / "images"
OUT.mkdir(exist_ok=True)
IMG.mkdir(exist_ok=True)

TARGET_SEC = 18 * 60 + 59
CRIT = {"E": "Echo", "D": "Delta", "C": "Charlie", "B": "Bravo", "A": "Alpha", "O": "Omega"}
NAVY, TEAL, AMBER, GREY = "#14365e", "#0e7c7b", "#e8a33d", "#8a94a6"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#cccccc",
                     "axes.grid": True, "grid.color": "#e6e9ee", "figure.dpi": 160})


def load():
    df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
    station_col = df.columns[2]
    df = df.rename(columns={station_col: "station_area"})
    df["station_area"] = df["station_area"].str.replace(" Fire Station", "", regex=False)
    df["date"] = pd.to_datetime(df["Date"], dayfirst=True)
    df["criticality_name"] = df["criticality"].map(CRIT)
    for c in ["TOC", "ORD", "MOB", "IA", "LS", "AH", "MAV", "CD"]:
        df[c + "_s"] = pd.to_timedelta(df[c].str.strip(), errors="coerce").dt.total_seconds()
    # --- timeline reconstruction (seconds, ORD anchored on incident date) ---
    df["ord_r"] = df["ORD_s"]
    queue_prev_day = df["ord_r"] + 86400 - df["TOC_s"]
    df["toc_r"] = np.where(df["TOC_s"] <= df["ord_r"], df["TOC_s"],
                           np.where(queue_prev_day <= 4 * 3600, df["TOC_s"] - 86400, np.nan))
    df["toc_invalid"] = df["toc_r"].isna()
    df["mob_r"] = np.where(df["MOB_s"] < df["ord_r"], df["MOB_s"] + 86400, df["MOB_s"])
    prev = df["mob_r"].fillna(df["ord_r"])
    df["ia_r"] = np.where(df["IA_s"] < prev, df["IA_s"] + 86400, df["IA_s"])
    df["queue_sec"] = df["ord_r"] - df["toc_r"]          # call -> vehicle ordered
    df["turnout_sec"] = df["mob_r"] - df["ord_r"]        # ordered -> mobile
    df["travel_sec"] = df["ia_r"] - df["mob_r"]          # mobile -> in attendance
    df["response_sec"] = df["ia_r"] - df["toc_r"]        # call -> in attendance
    for c in ["queue_sec", "turnout_sec", "travel_sec", "response_sec"]:
        df.loc[(df[c] < 0) | (df[c] > 6 * 3600), c] = np.nan
    df["response_valid"] = df["response_sec"].notna()
    df["within_target"] = np.where(df["response_valid"], df["response_sec"] <= TARGET_SEC, np.nan)
    clock_allowance = np.where(df["criticality"] == "E", 60, 180)
    df["response_official_approx_sec"] = df["response_sec"] - clock_allowance
    df["within_official_approx"] = np.where(
        df["response_valid"], df["response_official_approx_sec"] <= TARGET_SEC, np.nan)
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["hour"] = (df["TOC_s"] // 3600).astype("Int64")
    df["weekday"] = df["date"].dt.day_name()
    df["missing_ia"] = df["IA_s"].isna()
    return df


def kpi_block(d):
    v = d[d["response_valid"]]
    return {
        "incidents": len(d),
        "valid_response": len(v),
        "missing_ia_pct": round(100 * d["missing_ia"].mean(), 1),
        "invalid_toc_pct": round(100 * d["toc_invalid"].mean(), 1),
        "median_response_min": round(v["response_sec"].median() / 60, 1),
        "p90_response_min": round(v["response_sec"].quantile(0.9) / 60, 1),
        "pct_within_1859_valid": round(100 * (v["response_sec"] <= TARGET_SEC).mean(), 1),
        "pct_within_1859_all_incidents": round(100 * (v["response_sec"] <= TARGET_SEC).sum() / len(d), 1),
        "pct_within_official_approx_valid": round(
            100 * (v["response_official_approx_sec"] <= TARGET_SEC).mean(), 1),
        "median_queue_min": round(v["queue_sec"].median() / 60, 1),
        "p90_queue_min": round(v["queue_sec"].quantile(0.9) / 60, 1),
        "median_turnout_min": round(v["turnout_sec"].median() / 60, 1),
        "median_travel_min": round(v["travel_sec"].median() / 60, 1),
    }


def main():
    df = load()
    ed = df[df["criticality"].isin(["E", "D"])].copy()

    # ---------- headline / profile ----------
    headline = {
        "total_incidents": int(len(df)),
        "date_min": str(df["date"].min().date()), "date_max": str(df["date"].max().date()),
        "station_areas": int(df["station_area"].nunique()),
        "by_criticality": {CRIT[k]: int(v) for k, v in df["criticality"].value_counts().items()},
        "echo": kpi_block(df[df.criticality == "E"]),
        "delta": kpi_block(df[df.criticality == "D"]),
        "all": kpi_block(df),
        "targets_2025_nsp": {"echo_pct": 75, "delta_pct": 45, "threshold": "18:59"},
        "hse_published_2025": {
            "national_echo_pct": 72, "national_delta_pct": 45,
            "dublin_north_east_echo_pct": 80, "dublin_north_east_delta_pct": 50},
    }
    # segment decomposition: within vs missed, Echo/Delta
    seg = {}
    for code in ["E", "D"]:
        d = df[(df.criticality == code) & df.response_valid]
        seg[CRIT[code]] = {}
        for lab, sub in [("within", d[d.response_sec <= TARGET_SEC]),
                         ("missed", d[d.response_sec > TARGET_SEC])]:
            seg[CRIT[code]][lab] = {
                "n": int(len(sub)),
                "median_queue_min": round(sub.queue_sec.median() / 60, 1),
                "median_turnout_min": round(sub.turnout_sec.median() / 60, 1),
                "median_travel_min": round(sub.travel_sec.median() / 60, 1),
                "median_response_min": round(sub.response_sec.median() / 60, 1)}
    headline["segments_within_vs_missed"] = seg
    (OUT / "headline_metrics.json").write_text(json.dumps(headline, indent=2))
    print(json.dumps(headline, indent=2))

    # ---------- summary tables ----------
    prof = pd.DataFrame({
        "column": df.columns[:12],
        "blank": [int((df[c].astype(str).str.strip() == "").sum()) if c in df else None
                  for c in ["ID", "Date", "station_area", "criticality", "TOC", "ORD",
                            "MOB", "IA", "LS", "AH", "MAV", "CD"]]})
    prof["blank_pct"] = (100 * prof["blank"] / len(df)).round(1)
    prof.to_csv(OUT / "01_profile_blanks.csv", index=False)

    rows = []
    for (month, code), d in ed.groupby(["month", "criticality"]):
        b = kpi_block(d); b.update(month=month, criticality=CRIT[code]); rows.append(b)
    monthly = pd.DataFrame(rows).sort_values(["month", "criticality"])
    monthly.to_csv(OUT / "02_monthly_kpi.csv", index=False)

    rows = []
    for (station, code), d in ed.groupby(["station_area", "criticality"]):
        b = kpi_block(d); b.update(station_area=station, criticality=CRIT[code]); rows.append(b)
    station = pd.DataFrame(rows)
    station.to_csv(OUT / "03_station_area_kpi.csv", index=False)

    rows = []
    for (hour, code), d in ed.groupby(["hour", "criticality"]):
        b = kpi_block(d); b.update(hour=int(hour), criticality=CRIT[code]); rows.append(b)
    hourly = pd.DataFrame(rows).sort_values(["hour", "criticality"])
    hourly.to_csv(OUT / "04_hourly_kpi.csv", index=False)

    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heat = (ed[ed.criticality == "D"].groupby(["weekday", "hour"])["response_sec"]
            .median().div(60).unstack().reindex(order))
    heat.round(1).to_csv(OUT / "05_delta_median_response_weekday_hour.csv")

    dq = (df.groupby("station_area").agg(
        incidents=("ID", "count"),
        missing_ia_pct=("missing_ia", lambda x: round(100 * x.mean(), 1)),
        invalid_toc_pct=("toc_invalid", lambda x: round(100 * x.mean(), 1)),
        valid_response_pct=("response_valid", lambda x: round(100 * x.mean(), 1)))
        .reset_index().sort_values("missing_ia_pct", ascending=False))
    dq.to_csv(OUT / "06_data_quality_by_station_area.csv", index=False)

    validation = pd.DataFrame([
        ["Echo", headline["echo"]["pct_within_1859_valid"],
         headline["echo"]["pct_within_official_approx_valid"], 75, 72, 80],
        ["Delta", headline["delta"]["pct_within_1859_valid"],
         headline["delta"]["pct_within_official_approx_valid"], 45, 45, 50]],
        columns=["criticality", "dfb_patient_experienced_pct", "dfb_official_clock_approx_pct",
                 "hse_2025_target_pct", "hse_2025_national_pct", "hse_2025_dublin_north_east_pct"])
    validation.to_csv(OUT / "07_validation_vs_hse.csv", index=False)

    clean_cols = ["ID", "date", "month", "weekday", "hour", "station_area", "criticality",
                  "criticality_name", "TOC", "ORD", "MOB", "IA", "queue_sec", "turnout_sec",
                  "travel_sec", "response_sec", "response_official_approx_sec",
                  "within_target", "within_official_approx", "missing_ia", "toc_invalid",
                  "response_valid"]
    df[clean_cols].to_csv(OUT / "clean_incidents.csv", index=False)
    ed[clean_cols].to_csv(OUT / "dashboard_data_echo_delta.csv", index=False)

    # ---------- charts ----------
    # 1 monthly KPI
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for code, colour, target in [("Echo", NAVY, 75), ("Delta", TEAL, 45)]:
        m = monthly[monthly.criticality == code]
        ax.plot(m.month, m.pct_within_1859_valid, marker="o", color=colour, label=f"{code} (patient-experienced)")
        ax.axhline(target, color=colour, ls="--", lw=1)
        ax.text(0.1, target + 1, f"{code} target {target}%", color=colour, fontsize=8)
    ax.set_ylabel("% within 18:59 (valid response times)")
    ax.set_title("Dublin Fire Brigade 2025: Echo and Delta calls reached within 18:59, by month")
    ax.tick_params(axis="x", rotation=45); ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(IMG / "01_monthly_kpi.png"); fig.savefig(IMG / "01_monthly_kpi.svg"); plt.close(fig)

    # 2 station area, Delta sorted + Echo dots
    dlt = station[station.criticality == "Delta"].sort_values("pct_within_1859_valid")
    ech = station[station.criticality == "Echo"].set_index("station_area")
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.barh(dlt.station_area, dlt.pct_within_1859_valid, color=TEAL, alpha=.85, label="Delta % within 18:59")
    ax.scatter([ech.loc[s, "pct_within_1859_valid"] for s in dlt.station_area],
               dlt.station_area, color=NAVY, zorder=3, label="Echo % within 18:59")
    ax.axvline(45, color=TEAL, ls="--", lw=1); ax.axvline(75, color=NAVY, ls="--", lw=1)
    for i, (s, v, n) in enumerate(zip(dlt.station_area, dlt.pct_within_1859_valid, dlt.valid_response)):
        ax.text(v + 1, i, f"{v:.0f}%  (n={n:,})", va="center", fontsize=8)
    ax.set_xlim(0, 105); ax.set_xlabel("% within 18:59, patient-experienced (IA − TOC), valid response times")
    ax.set_title("Where it misses: by station area of the incident (not the responding crew)")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout(); fig.savefig(IMG / "02_station_area_kpi.png"); fig.savefig(IMG / "02_station_area_kpi.svg"); plt.close(fig)

    # 3 heatmap weekday x hour, Delta median
    fig, ax = plt.subplots(figsize=(10, 3.6))
    im = ax.imshow(heat.values, aspect="auto", cmap="YlOrRd", vmin=10, vmax=45)
    ax.set_xticks(range(24)); ax.set_xticklabels(range(24), fontsize=8)
    ax.set_yticks(range(7)); ax.set_yticklabels(order, fontsize=8)
    ax.set_xlabel("Hour of call (TOC)"); ax.grid(False)
    ax.set_title("Delta median response time (minutes) by weekday and hour")
    fig.colorbar(im, ax=ax, shrink=.9, label="median minutes")
    fig.tight_layout(); fig.savefig(IMG / "03_delta_heatmap.png"); fig.savefig(IMG / "03_delta_heatmap.svg"); plt.close(fig)

    # 4 volume + KPI by hour (Delta)
    h = hourly[hourly.criticality == "Delta"]
    fig, ax1 = plt.subplots(figsize=(9, 4.0))
    ax1.bar(h.hour, h.incidents, color=GREY, alpha=.55, label="Delta incidents")
    ax1.set_xlabel("Hour of call"); ax1.set_ylabel("Delta incidents in 2025")
    ax2 = ax1.twinx(); ax2.grid(False)
    ax2.plot(h.hour, h.pct_within_1859_valid, color=TEAL, marker="o", label="Delta % within 18:59")
    ax2.axhline(45, color=TEAL, ls="--", lw=1); ax2.set_ylabel("% within 18:59"); ax2.set_ylim(0, 80)
    ax1.set_title("When it misses: Delta demand peaks in the evening, performance troughs with it")
    fig.tight_layout(); fig.savefig(IMG / "04_hourly_volume_kpi.png"); fig.savefig(IMG / "04_hourly_volume_kpi.svg"); plt.close(fig)

    # 5 segment decomposition
    labels, queue, turnout, travel = [], [], [], []
    for code in ["E", "D"]:
        d = df[(df.criticality == code) & df.response_valid]
        labels.append(CRIT[code])
        queue.append(d.queue_sec.median() / 60); turnout.append(d.turnout_sec.median() / 60)
        travel.append(d.travel_sec.median() / 60)
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    x = np.arange(2)
    ax.bar(x, queue, color=AMBER, label="Queue: call → vehicle ordered (TOC→ORD)")
    ax.bar(x, turnout, bottom=queue, color=GREY, label="Turnout: ordered → mobile (ORD→MOB)")
    ax.bar(x, travel, bottom=np.array(queue) + np.array(turnout), color=NAVY,
           label="Travel: mobile → in attendance (MOB→IA)")
    for i in range(2):
        total = queue[i] + turnout[i] + travel[i]
        ax.text(i, total + .6, f"sum of medians {total:.1f} min", ha="center", fontsize=9)
        ax.text(i, queue[i] / 2, f"{queue[i]:.1f}", ha="center", va="center", fontsize=9)
        ax.text(i, queue[i] + turnout[i] + travel[i] / 2, f"{travel[i]:.1f}",
                ha="center", va="center", color="white", fontsize=9)
    ax.set_xticks(x); ax.set_xticklabels(labels); ax.set_ylabel("median minutes")
    ax.set_title("Where the time goes: the queue before a vehicle is ordered is the Delta problem")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(IMG / "05_segment_decomposition.png"); fig.savefig(IMG / "05_segment_decomposition.svg"); plt.close(fig)

    # 6 data quality
    fig, ax = plt.subplots(figsize=(9, 4.6))
    dqs = dq.sort_values("missing_ia_pct")
    ax.barh(dqs.station_area, dqs.missing_ia_pct, color=AMBER, label="% incidents with no IA time")
    ax.barh(dqs.station_area, dqs.invalid_toc_pct, color=NAVY, alpha=.8, label="% invalid TOC")
    ax.set_xlabel("% of incidents"); ax.legend(frameon=False, fontsize=8)
    ax.set_title("Can you trust it? Missing arrival times and invalid call times by station area")
    fig.tight_layout(); fig.savefig(IMG / "06_data_quality.png"); fig.savefig(IMG / "06_data_quality.svg"); plt.close(fig)

    # 7 validation
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    cats = ["Echo\n(patient)", "Echo\n(official-clock\napprox.)", "Echo\nHSE target", "Echo\nHSE national",
            "Echo\nDublin & NE", "Delta\n(patient)", "Delta\n(official-clock\napprox.)", "Delta\nHSE target",
            "Delta\nHSE national", "Delta\nDublin & NE"]
    vals = [headline["echo"]["pct_within_1859_valid"], headline["echo"]["pct_within_official_approx_valid"],
            75, 72, 80, headline["delta"]["pct_within_1859_valid"],
            headline["delta"]["pct_within_official_approx_valid"], 45, 45, 50]
    colours = [NAVY, TEAL, GREY, GREY, GREY, NAVY, TEAL, GREY, GREY, GREY]
    ax.bar(cats, vals, color=colours)
    for i, v in enumerate(vals):
        ax.text(i, v + 1.5, f"{v:.0f}%", ha="center", fontsize=9)
    ax.set_ylim(0, 95); ax.set_ylabel("% within 18:59")
    ax.set_title("Method check: this analysis (DFB only) vs HSE-published 2025 figures")
    ax.tick_params(axis="x", labelsize=7.5)
    fig.tight_layout(); fig.savefig(IMG / "07_validation_vs_hse.png"); fig.savefig(IMG / "07_validation_vs_hse.svg"); plt.close(fig)

    print("Wrote outputs to", OUT, "and charts to", IMG)


if __name__ == "__main__":
    main()
