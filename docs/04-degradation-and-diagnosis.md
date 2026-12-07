# 04 — Degradation and diagnosis

## Degradation

Degradation is measured as the change in median heat rate (recent
14 days vs baseline 14 days), plus the slope of the recent trend.
In the synthetic data, heat rate rises steadily before the wash,
falls part-way after it, and then rises again more slowly. That
shape — gradual rise, partial recovery after washing, slow rebuild
— is the signature of compressor fouling, not of a permanent fault.
A permanent fault does not get better after a wash.

Supporting signals for fouling:

- Compressor discharge pressure falls as fouling grows.
- Exhaust temperature rises.
- Power output at a given load falls slightly.

No single signal is enough on its own. The diagnosis module
requires at least two.

## Alarm and event tracing

Alarms are evaluated per day (`anomalies.check_row`) and then
grouped into events (`anomalies.trace_events`): consecutive flagged
days for the same parameter become one event with a start, an end,
a duration, and a peak. That turns "47 alarm rows" into "a 7-day
vibration event, 2026-04-01 to 2026-04-07, peak 7.9 mm/s" — which
is what a report, and a maintenance planner, actually needs.

Early-warning flags fire before the alarm thresholds: heat rate
1.5-3 % above baseline, vibration or spread above their normal
ranges. They are prompts to watch, not alarms.

## Diagnosis rules

| Finding | Needs | Action |
| --- | --- | --- |
| Compressor fouling | 2+ of: heat rate up, discharge pressure down, exhaust temp up | Offline water wash; re-trend 7-14 days |
| Vibration / bearing / balance | Vibration alarm event | Bearing, balance, alignment inspection |
| Combustion anomaly | Exhaust-spread alarm event | Combustor / fuel-nozzle inspection |
| Partial recovery after wash | Heat rate improved > 1 % after wash | Confirm recovery holds; plan next wash by condition |

Crucially, a water wash is never recommended as the fix for
vibration or combustion findings. Washing a bearing problem wastes
the outage and delays the real inspection.

## Limits

- Rule-based, not model-based. It will miss failure modes that are
  not in its rules, and it can be fooled by a sensor fault that
  looks like a machine fault. Sensor validation is out of scope.
- Daily data cannot resolve fast transients. A trip or a start-up
  transient needs higher-frequency data.
- Standards (ASME, API, ISO) are cited by name only where relevant;
  no clause numbers or limits from them are reproduced or claimed.
  The thresholds here are illustrative estimates.
