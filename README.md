# Gas-Turbine Performance and Degradation Analysis

A Python project that takes gas-turbine operating data, calculates
performance (heat rate and LHV electrical efficiency), tracks
degradation over time, flags abnormal events, and produces a
root-cause / fault-diagnosis report with maintenance recommendations
— including water-wash timing.

> **SYNTHETIC DATA ONLY.** Every number in this repository is
> computer-generated synthetic data. It is **not** real plant data,
> **not** Aurelia iA400 data, and it has **not** been validated on a
> real installation. Thresholds are illustrative estimates. See
> [`data/README.md`](data/README.md).

## Problem

A gas turbine rarely fails without warning. It degrades gradually —
compressor fouling raises heat rate and exhaust temperature, lowers
efficiency and discharge pressure — and it throws occasional sharp
events: a vibration excursion, a widening exhaust-temperature spread.
The job of a digitalization engineer is to turn that operating data
into an early answer: *what is degrading, why, and what should
maintenance do, and when?*

This project does that end to end on daily operating data, in plain
Python with no extra packages.

## Who it is for

Engineers who monitor gas-turbine or combined-cycle performance,
review operating data for degradation, or plan condition-based
maintenance. It is also a portfolio project for a Digitalization
Engineer role: it shows the data pipeline, the performance maths,
the alarm tracing, and the diagnosis — not just a chart.

## What it does

1. **Generates synthetic daily data** (180 days, deterministic seed):
   gradual compressor fouling, a vibration event, a water wash that
   partially restores performance, and an exhaust-temperature spread
   event.
2. **Calculates performance** per day: heat rate (kJ/kWh) and LHV
   electrical efficiency (%) from power, fuel flow and fuel LHV.
3. **Trends degradation**: baseline (first 14 days) vs current
   (last 14 days), rolling averages, and trend slopes.
4. **Traces alarms and events**: threshold + deviation rules group
   consecutive flagged days into events, with early-warning flags
   before an alarm fires.
5. **Diagnoses root cause** with conservative rules (fouling,
   vibration/bearing, combustion), each with evidence, confidence,
   and a recommended action.
6. **Writes a Markdown diagnostic report** with a water-wash
   recommendation based on the heat-rate trend, not a fixed calendar.

## Mapping to the Digitalization Engineer role

| Duty (Jereh posting) | Where this project covers it |
| --- | --- |
| Monitor real-time and historical operational data | Daily synthetic series; `src/turbine_analysis/generate_data.py` |
| Trend analysis, performance calculation, degradation assessment | `performance.py`, `trends.py` |
| Analyse combustion, vibration, temperature, efficiency, emissions proxies | Exhaust temp / spread, vibration, heat rate, efficiency in the data and rules |
| Identify risks: combustion instability, abnormal vibration, performance degradation | `anomalies.py` events; vibration and spread events in the data |
| Review and trace alarms, abnormal events, unplanned shutdowns | `anomalies.trace_events` groups consecutive flagged days |
| Root-cause analysis and fault-diagnosis reports | `diagnosis.py`, `reports/sample_report.md` |
| Health monitoring and early warning | Early-warning flags in `anomalies.py` |
| Condition-based / predictive maintenance | Water-wash trigger + projection in `report.py` |
| Technical guidance for water washing and maintenance planning | Maintenance section of the sample report |
| Technical analysis reports and recommendations | `reports/sample_report.md` |

## Status

Working code, tests passing, report generated from the synthetic
data. Limits, stated plainly:

- Synthetic data only; thresholds are illustrative, not OEM or site
  limits, and not a substitute for a protection system or OEM manual.
- Daily averages only — fast transients, start/stop events and trip
  data are not modelled.
- Diagnosis is rule-based and conservative; it supports, and does
  not replace, an engineer's judgement.

## Architecture

```
synthetic daily data (generate_data.py)
        |
        v
performance.py  -- heat rate, LHV efficiency
        |
        v
trends.py         -- baseline vs current, slopes
        |
        v
anomalies.py      -- alarm/event tracing, early warning
        |
        v
diagnosis.py      -- rule-based root cause + actions
        |
        v
report.py         -- Markdown diagnostic report
```

## How to run

Python 3.10+; standard library only, no extra packages.

```bash
# From the repo root:
python tools/run_analysis.py

# Regenerate the synthetic data with a different seed:
python tools/run_analysis.py --regenerate --seed 7

# Run the tests:
PYTHONPATH=src python -m unittest discover -s tests -v
```

`tools/run_analysis.py` adds `src/` to the path for you. The
equivalent direct module run is
`PYTHONPATH=src python -m turbine_analysis.run`.

Outputs:

- `data/synthetic_turbine_data.csv` — 180 daily rows
- `reports/sample_report.md` — the generated diagnostic report

## Repository map

| Path | Contents |
| --- | --- |
| `README.md` | This file |
| `src/turbine_analysis/` | `generate_data.py`, `performance.py`, `trends.py`, `anomalies.py`, `diagnosis.py`, `report.py`, `run.py` |
| `tools/run_analysis.py` | Thin CLI wrapper that adds `src/` to the path |
| `data/` | Generated synthetic CSV + `data/README.md` on how it was made |
| `tests/` | `unittest` tests for performance, trends, and diagnosis |
| `docs/` | `01-overview.md` to `05-maintenance.md`, plus `reading-plan.md` |
| `reports/sample_report.md` | The actual generated report |
| `examples/` | Points to the sample report (see `examples/README.md`) |

## Author

Abdulrahman Mohammad — electrical and controls engineer (BSEE).
Generic single-shaft gas turbine; vendor-neutral, no OEM model is
named or implied.
