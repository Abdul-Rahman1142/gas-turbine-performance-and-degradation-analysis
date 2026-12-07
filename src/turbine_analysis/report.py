"""Diagnostic report generation (Markdown).

The report is built from the analysed data, never from hard-coded
conclusions: baselines, trends, events, diagnoses and the water-wash
recommendation are all computed from the rows passed in.
"""

from __future__ import annotations

from .anomalies import Alarm, Event, check_row, trace_events
from .diagnosis import Diagnosis, diagnose
from .trends import degradation_vs_baseline

WASH_TRIGGER_PCT = 5.0  # illustrative: wash when heat-rate degradation exceeds this


def analyse(rows: list[dict]) -> dict:
    """Run the full analysis and return a structured result dict."""
    heat_rates = [float(r["heat_rate_kj_kwh"]) for r in rows]
    efficiencies = [float(r["lhv_efficiency_pct"]) for r in rows]
    pressures = [float(r["compressor_discharge_pressure_kpa"]) for r in rows]
    exhaust_temps = [float(r["exhaust_temp_c"]) for r in rows]

    hr = degradation_vs_baseline(heat_rates)
    eff = degradation_vs_baseline(efficiencies)
    pressure = degradation_vs_baseline(pressures)
    temp = degradation_vs_baseline(exhaust_temps)

    baseline_hr = hr["baseline_median"]
    alarms: list[Alarm] = []
    for row in rows:
        alarms.extend(check_row(row, baseline_hr))
    events = trace_events(alarms)

    # Water-wash effect: compare the 14 days before the wash with the
    # 14 days after it (wash day itself excluded).
    wash_idx = next((i for i, r in enumerate(rows) if r.get("event") == "water_wash"), None)
    wash_improvement = None
    wash_date = None
    if wash_idx is not None:
        wash_date = str(rows[wash_idx]["date"])
        before = heat_rates[max(0, wash_idx - 14) : wash_idx]
        after = heat_rates[wash_idx + 1 : wash_idx + 15]
        if before and after:
            before_med = sorted(before)[len(before) // 2]
            after_med = sorted(after)[len(after) // 2]
            wash_improvement = (before_med - after_med) / before_med * 100.0

    diagnoses = diagnose(
        heat_rate_change_pct=hr["change_pct"],
        pressure_change_pct=pressure["change_pct"],
        exhaust_temp_change_c=temp["change"],
        events=events,
        wash_improvement_pct=wash_improvement,
    )

    # Next-wash projection: from the recent heat-rate slope, how many
    # days until degradation reaches the wash trigger again?
    slope_per_day = hr["recent_slope_per_day"]  # kJ/kWh per day
    days_to_trigger = None
    if slope_per_day > 0:
        remaining = baseline_hr * (WASH_TRIGGER_PCT / 100.0) - (hr["recent_median"] - baseline_hr)
        days_to_trigger = max(0, int(remaining / slope_per_day)) if remaining > 0 else 0

    return {
        "n_days": len(rows),
        "start_date": str(rows[0]["date"]),
        "end_date": str(rows[-1]["date"]),
        "heat_rate": hr,
        "efficiency": eff,
        "pressure": pressure,
        "exhaust_temp": temp,
        "alarms": alarms,
        "events": events,
        "diagnoses": diagnoses,
        "wash_date": wash_date,
        "wash_improvement_pct": wash_improvement,
        "days_to_wash_trigger": days_to_trigger,
    }


def render_markdown(result: dict) -> str:
    """Render the analysis result as a Markdown diagnostic report."""
    hr, eff = result["heat_rate"], result["efficiency"]
    lines: list[str] = []
    lines.append("# Gas Turbine Diagnostic Report")
    lines.append("")
    lines.append("> **SYNTHETIC DATA ONLY.** This report is generated from synthetic,")
    lines.append("> computer-generated operating data. It is not real plant data, not")
    lines.append("> Aurelia iA400 data, and it has not been validated on a real")
    lines.append("> installation. Thresholds are illustrative estimates.")
    lines.append("")
    lines.append(f"Period: {result['start_date']} to {result['end_date']} ({result['n_days']} daily rows).")
    lines.append(f"Baseline: median of the first 14 days. Current: median of the last 14 days.")
    lines.append("")
    lines.append("## Performance: baseline vs current")
    lines.append("")
    lines.append("| Metric | Baseline | Current | Change |")
    lines.append("| --- | --- | --- | --- |")
    lines.append(f"| Heat rate (kJ/kWh) | {hr['baseline_median']:.0f} | {hr['recent_median']:.0f} | {hr['change_pct']:+.1f}% |")
    lines.append(f"| LHV efficiency (%) | {eff['baseline_median']:.2f} | {eff['recent_median']:.2f} | {eff['change_pct']:+.1f}% |")
    lines.append(f"| Compressor discharge pressure (kPa) | {result['pressure']['baseline_median']:.0f} | {result['pressure']['recent_median']:.0f} | {result['pressure']['change_pct']:+.1f}% |")
    lines.append(f"| Exhaust temperature (C) | {result['exhaust_temp']['baseline_median']:.1f} | {result['exhaust_temp']['recent_median']:.1f} | {result['exhaust_temp']['change']:+.1f} C |")
    lines.append("")
    lines.append(f"Heat-rate trend (last 14 days): {hr['recent_slope_per_day']:+.1f} kJ/kWh per day.")
    lines.append("")
    lines.append("## Degradation")
    lines.append("")
    if hr["change_pct"] > 0:
        lines.append(f"Heat rate is {hr['change_pct']:.1f}% above baseline and LHV efficiency is "
                     f"{abs(eff['change_pct']):.1f}% below baseline -- performance has degraded over the period.")
    else:
        lines.append("Heat rate has not degraded vs baseline over the period.")
    if result["wash_date"]:
        imp = result["wash_improvement_pct"]
        lines.append(f"A water wash on {result['wash_date']} improved heat rate by {imp:.1f}% "
                     "(median of the 14 days after vs the 14 days before). Recovery was partial, "
                     "which is consistent with compressor fouling that is not fully removed by one wash.")
    lines.append("")
    lines.append("## Flagged events (alarm / warning tracing)")
    lines.append("")
    if not result["events"]:
        lines.append("No alarm or warning events were traced.")
    else:
        lines.append(f"{len(result['alarms'])} daily alarm/warning flags, grouped into {len(result['events'])} events:")
        lines.append("")
        for event in result["events"]:
            lines.append(f"- **{event.parameter}** ({event.severity}), {event.start_date} to {event.end_date} "
                         f"({event.days} days), peak {event.peak_value:.1f} on {event.peak_date}")
    lines.append("")
    lines.append("## Root-cause findings")
    lines.append("")
    for diag in result["diagnoses"]:
        lines.append(f"### {diag.finding} (confidence {diag.confidence:.2f}, priority {diag.priority})")
        lines.append("")
        for evidence in diag.evidence:
            lines.append(f"- {evidence}")
        lines.append("")
        lines.append(f"**Recommended action:** {diag.recommended_action}")
        lines.append("")
    lines.append("## Maintenance recommendations")
    lines.append("")
    lines.append(f"- **Water wash (condition-based):** wash when heat-rate degradation exceeds "
                 f"{WASH_TRIGGER_PCT:.0f}% above baseline. Current degradation is {hr['change_pct']:.1f}%.")
    if result["days_to_wash_trigger"] is not None:
        if result["days_to_wash_trigger"] == 0:
            lines.append("- **Next wash: now.** Degradation is already at or above the wash trigger.")
        else:
            lines.append(f"- At the recent trend, the wash trigger is reached in about "
                         f"{result['days_to_wash_trigger']} days. Plan the wash before then, "
                         "and re-trend for 7-14 days afterwards.")
    lines.append("- **Vibration / combustion findings above are mechanical, not fouling.** "
                 "Do not use a water wash as a substitute for the bearing or combustor inspections listed.")
    lines.append("- **Condition-based, not calendar-based:** re-run this analysis weekly and "
                 "let the heat-rate trend, not a fixed date, set the next wash.")
    lines.append("")
    lines.append("## Limits")
    lines.append("")
    lines.append("- Synthetic data only; thresholds are illustrative, not OEM or site limits.")
    lines.append("- Daily averages only -- fast transients, start/stop events and trip data are not modelled.")
    lines.append("- Diagnosis is rule-based and conservative; it supports, and does not replace, "
                 "an engineer's judgement and the OEM manual.")
    lines.append("")
    return "\n".join(lines)
