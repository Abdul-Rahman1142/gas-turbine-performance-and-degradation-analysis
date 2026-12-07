# 05 — Maintenance

## Condition-based water washing

The wash trigger in this project is illustrative: wash when heat
rate is more than 5 % above baseline. The report also projects,
from the recent heat-rate slope, how many days remain before that
trigger is reached again. That is the maintenance decision in one
line: wash on condition, not on a fixed calendar date.

Why condition-based: fouling rate depends on ambient dust, inlet
filtration, load, and operating hours. A fixed 90-day wash wastes
outages when the machine is clean and arrives late when it is not.
The trend sets the date.

## After a wash

1. Re-trend heat rate for 7-14 days.
2. If heat rate recovers substantially, the diagnosis (fouling) is
   confirmed and the next wash can be planned from the new trend.
3. If it does not recover, escalate: the loss is not (only) fouling
   — inspect the compressor (blades, seals, inlet filtration).

In the synthetic data, recovery after the wash is partial, which
is realistic: one wash rarely returns a fouled compressor to
as-new condition.

## What a wash does not fix

- Vibration (bearing, balance, alignment) — needs a mechanical
  inspection.
- Exhaust-temperature spread (combustor, fuel nozzles) — needs a
  combustion inspection.
- A permanent performance loss (e.g. blade damage) — needs an
  overhaul assessment.

## Planning cadence

Re-run the analysis weekly on fresh data. Each run updates the
baseline comparison, the event trace, and the projected wash date.
That weekly rhythm is the condition-based maintenance loop this
project is meant to support.
