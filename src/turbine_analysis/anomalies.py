"""Alarm and event tracing: threshold + deviation rules, early warning.

Thresholds in this module are ILLUSTRATIVE estimates for a generic
single-shaft gas turbine on synthetic data. They are not validated
limits, not OEM limits, and not a substitute for the machine's
protection system or the OEM manual. A real installation must use
its own site/OEM alarm limits.

Rules (evaluated per daily row, against the baseline heat rate):
- heat_rate: warning at > +3 % vs baseline, alarm at > +6 %
- vibration: warning at > 4.5 mm/s, alarm at > 7.1 mm/s
- exhaust-temp spread: warning at > 25 C, alarm at > 35 C
- exhaust temp: warning at > 580 C, alarm at > 600 C

Consecutive flagged days are grouped into events so the report can
trace an alarm from first occurrence to recovery.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Illustrative thresholds -- see module docstring. Do not treat as OEM limits.
HEAT_RATE_WARN_PCT = 3.0
HEAT_RATE_ALARM_PCT = 6.0
VIBRATION_WARN_MM_S = 4.5
VIBRATION_ALARM_MM_S = 7.1
SPREAD_WARN_C = 25.0
SPREAD_ALARM_C = 35.0
EXHAUST_TEMP_WARN_C = 580.0
EXHAUST_TEMP_ALARM_C = 600.0


@dataclass
class Alarm:
    date: str
    parameter: str
    severity: str  # "warning" or "alarm"
    value: float
    threshold: float
    message: str


@dataclass
class Event:
    parameter: str
    severity: str
    start_date: str
    end_date: str
    days: int
    peak_value: float
    peak_date: str
    messages: list[str] = field(default_factory=list)


def check_row(row: dict, baseline_heat_rate: float) -> list[Alarm]:
    """Return all alarms/warnings triggered by one daily row."""
    alarms: list[Alarm] = []
    date = str(row["date"])
    hr = float(row["heat_rate_kj_kwh"])
    dev_pct = (hr - baseline_heat_rate) / baseline_heat_rate * 100.0
    if dev_pct > HEAT_RATE_ALARM_PCT:
        alarms.append(Alarm(date, "heat_rate", "alarm", hr, baseline_heat_rate * 1.06,
                            f"Heat rate {dev_pct:.1f}% above baseline (alarm > +{HEAT_RATE_ALARM_PCT:.0f}%)"))
    elif dev_pct > HEAT_RATE_WARN_PCT:
        alarms.append(Alarm(date, "heat_rate", "warning", hr, baseline_heat_rate * 1.03,
                            f"Heat rate {dev_pct:.1f}% above baseline (warning > +{HEAT_RATE_WARN_PCT:.0f}%)"))

    vib = float(row["vibration_mm_s"])
    if vib > VIBRATION_ALARM_MM_S:
        alarms.append(Alarm(date, "vibration", "alarm", vib, VIBRATION_ALARM_MM_S,
                            f"Vibration {vib:.1f} mm/s above alarm limit {VIBRATION_ALARM_MM_S} mm/s"))
    elif vib > VIBRATION_WARN_MM_S:
        alarms.append(Alarm(date, "vibration", "warning", vib, VIBRATION_WARN_MM_S,
                            f"Vibration {vib:.1f} mm/s above warning limit {VIBRATION_WARN_MM_S} mm/s"))

    spread = float(row["exhaust_temp_spread_c"])
    if spread > SPREAD_ALARM_C:
        alarms.append(Alarm(date, "exhaust_temp_spread", "alarm", spread, SPREAD_ALARM_C,
                            f"Exhaust-temp spread {spread:.0f} C above alarm limit {SPREAD_ALARM_C:.0f} C"))
    elif spread > SPREAD_WARN_C:
        alarms.append(Alarm(date, "exhaust_temp_spread", "warning", spread, SPREAD_WARN_C,
                            f"Exhaust-temp spread {spread:.0f} C above warning limit {SPREAD_WARN_C:.0f} C"))

    temp = float(row["exhaust_temp_c"])
    if temp > EXHAUST_TEMP_ALARM_C:
        alarms.append(Alarm(date, "exhaust_temp", "alarm", temp, EXHAUST_TEMP_ALARM_C,
                            f"Exhaust temp {temp:.0f} C above alarm limit {EXHAUST_TEMP_ALARM_C:.0f} C"))
    elif temp > EXHAUST_TEMP_WARN_C:
        alarms.append(Alarm(date, "exhaust_temp", "warning", temp, EXHAUST_TEMP_WARN_C,
                            f"Exhaust temp {temp:.0f} C above warning limit {EXHAUST_TEMP_WARN_C:.0f} C"))
    return alarms


def trace_events(alarms: list[Alarm]) -> list[Event]:
    """Group consecutive daily alarms for one parameter into events."""
    events: list[Event] = []
    # Group by (parameter, severity), preserving date order.
    by_key: dict[tuple[str, str], list[Alarm]] = {}
    for alarm in alarms:
        by_key.setdefault((alarm.parameter, alarm.severity), []).append(alarm)

    for (parameter, severity), group in by_key.items():
        group = sorted(group, key=lambda a: a.date)
        current: list[Alarm] = [group[0]]
        for alarm in group[1:]:
            # Consecutive calendar days: compare ISO dates via ordinal.
            from datetime import date as _date

            prev = _date.fromisoformat(current[-1].date)
            this = _date.fromisoformat(alarm.date)
            if (this - prev).days == 1:
                current.append(alarm)
            else:
                events.append(_event_from(current, parameter, severity))
                current = [alarm]
        events.append(_event_from(current, parameter, severity))

    return sorted(events, key=lambda e: (e.start_date, e.parameter))


def _event_from(group: list[Alarm], parameter: str, severity: str) -> Event:
    peak = max(group, key=lambda a: a.value)
    return Event(
        parameter=parameter,
        severity=severity,
        start_date=group[0].date,
        end_date=group[-1].date,
        days=len(group),
        peak_value=peak.value,
        peak_date=peak.date,
        messages=[a.message for a in group],
    )


def early_warning_flags(row: dict, baseline_heat_rate: float) -> list[str]:
    """Return early-warning flags for a row, before any alarm fires.

    Early warning = heat rate 1.5-3 % above baseline, or vibration /
    spread trending above their normal (pre-event) ranges. These are
    prompts to watch, not alarms.
    """
    flags: list[str] = []
    dev_pct = (float(row["heat_rate_kj_kwh"]) - baseline_heat_rate) / baseline_heat_rate * 100.0
    if 1.5 < dev_pct <= HEAT_RATE_WARN_PCT:
        flags.append(f"Early warning: heat rate {dev_pct:.1f}% above baseline (approaching +3% warning)")
    if 3.5 < float(row["vibration_mm_s"]) <= VIBRATION_WARN_MM_S:
        flags.append(f"Early warning: vibration {float(row['vibration_mm_s']):.1f} mm/s elevated (normal ~2-3 mm/s)")
    if 18.0 < float(row["exhaust_temp_spread_c"]) <= SPREAD_WARN_C:
        flags.append(f"Early warning: exhaust-temp spread {float(row['exhaust_temp_spread_c']):.0f} C elevated")
    return flags
