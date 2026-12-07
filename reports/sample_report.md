# Gas Turbine Diagnostic Report

> **SYNTHETIC DATA ONLY.** This report is generated from synthetic,
> computer-generated operating data. It is not real plant data, not
> Aurelia iA400 data, and it has not been validated on a real
> installation. Thresholds are illustrative estimates.

Period: 2026-01-01 to 2026-06-29 (180 daily rows).
Baseline: median of the first 14 days. Current: median of the last 14 days.

## Performance: baseline vs current

| Metric | Baseline | Current | Change |
| --- | --- | --- | --- |
| Heat rate (kJ/kWh) | 10220 | 10622 | +3.9% |
| LHV efficiency (%) | 35.22 | 33.89 | -3.8% |
| Compressor discharge pressure (kPa) | 1143 | 1116 | -2.4% |
| Exhaust temperature (C) | 534.8 | 544.6 | +9.9 C |

Heat-rate trend (last 14 days): +5.3 kJ/kWh per day.

## Degradation

Heat rate is 3.9% above baseline and LHV efficiency is 3.8% below baseline -- performance has degraded over the period.
A water wash on 2026-05-01 improved heat rate by 6.2% (median of the 14 days after vs the 14 days before). Recovery was partial, which is consistent with compressor fouling that is not fully removed by one wash.

## Flagged events (alarm / warning tracing)

117 daily alarm/warning flags, grouped into 22 events:

- **heat_rate** (warning), 2026-02-06 to 2026-02-08 (3 days), peak 10630.0 on 2026-02-07
- **heat_rate** (warning), 2026-02-10 to 2026-02-10 (1 days), peak 10589.0 on 2026-02-10
- **heat_rate** (warning), 2026-02-12 to 2026-03-15 (32 days), peak 10824.0 on 2026-03-05
- **heat_rate** (alarm), 2026-03-16 to 2026-03-16 (1 days), peak 10860.0 on 2026-03-16
- **heat_rate** (warning), 2026-03-17 to 2026-03-18 (2 days), peak 10821.0 on 2026-03-18
- **heat_rate** (alarm), 2026-03-19 to 2026-03-20 (2 days), peak 10877.0 on 2026-03-19
- **heat_rate** (warning), 2026-03-21 to 2026-03-22 (2 days), peak 10826.0 on 2026-03-21
- **heat_rate** (alarm), 2026-03-23 to 2026-03-24 (2 days), peak 10883.0 on 2026-03-23
- **heat_rate** (warning), 2026-03-25 to 2026-03-25 (1 days), peak 10765.0 on 2026-03-25
- **heat_rate** (alarm), 2026-03-26 to 2026-03-26 (1 days), peak 10910.0 on 2026-03-26
- **heat_rate** (warning), 2026-03-27 to 2026-03-27 (1 days), peak 10814.0 on 2026-03-27
- **heat_rate** (alarm), 2026-03-28 to 2026-04-30 (34 days), peak 11143.0 on 2026-04-30
- **vibration** (warning), 2026-04-01 to 2026-04-01 (1 days), peak 7.0 on 2026-04-01
- **vibration** (alarm), 2026-04-02 to 2026-04-07 (6 days), peak 8.3 on 2026-04-06
- **exhaust_temp_spread** (alarm), 2026-05-21 to 2026-05-28 (8 days), peak 47.8 on 2026-05-22
- **heat_rate** (warning), 2026-05-30 to 2026-05-30 (1 days), peak 10566.0 on 2026-05-30
- **heat_rate** (warning), 2026-06-01 to 2026-06-01 (1 days), peak 10538.0 on 2026-06-01
- **heat_rate** (warning), 2026-06-04 to 2026-06-04 (1 days), peak 10558.0 on 2026-06-04
- **heat_rate** (warning), 2026-06-08 to 2026-06-09 (2 days), peak 10573.0 on 2026-06-09
- **heat_rate** (warning), 2026-06-12 to 2026-06-13 (2 days), peak 10600.0 on 2026-06-13
- **heat_rate** (warning), 2026-06-16 to 2026-06-17 (2 days), peak 10648.0 on 2026-06-17
- **heat_rate** (warning), 2026-06-19 to 2026-06-29 (11 days), peak 10692.0 on 2026-06-28

## Root-cause findings

### Abnormal vibration -- bearing / balance / alignment suspect (confidence 0.80, priority high)

- Vibration alarm event 2026-04-02 to 2026-04-07 (6 days), peak 8.3 mm/s
- Vibration is not explained by compressor fouling alone

**Recommended action:** Inspect bearing condition, rotor balance and alignment, and review vibration spectra/trend. A water wash will not fix vibration -- do not delay the mechanical inspection.

### Combustion anomaly -- exhaust-temperature spread suspect (confidence 0.80, priority high)

- Exhaust-temp spread alarm event 2026-05-21 to 2026-05-28 (8 days), peak 48 C
- High spread with otherwise normal vibration points to combustion, not rotation

**Recommended action:** Inspect combustor, fuel nozzles and fuel distribution; check for a blocked or damaged nozzle and review combustion tuning records.

### Compressor fouling (most likely root cause of the performance loss) (confidence 0.95, priority medium)

- Heat rate 3.9% above baseline
- Compressor discharge pressure -2.4% below baseline
- Exhaust temperature 9.9 C above baseline
- Heat-rate alarm/warning event(s): 19 traced, longest 34 days
- Heat rate improved 6.2% after water wash -- consistent with fouling, not a permanent fault

**Recommended action:** Schedule an offline water wash, then re-trend heat rate for 7-14 days. If heat rate does not recover after washing, escalate to a compressor inspection (blades, seals, inlet filtration).

### Partial performance recovery after water wash (confidence 0.85, priority medium)

- Heat rate improved 6.2% after the water wash

**Recommended action:** Confirm the recovery holds for 7-14 days. Plan the next wash on a condition basis (see the maintenance section), not on a fixed calendar.

## Maintenance recommendations

- **Water wash (condition-based):** wash when heat-rate degradation exceeds 5% above baseline. Current degradation is 3.9%.
- At the recent trend, the wash trigger is reached in about 20 days. Plan the wash before then, and re-trend for 7-14 days afterwards.
- **Vibration / combustion findings above are mechanical, not fouling.** Do not use a water wash as a substitute for the bearing or combustor inspections listed.
- **Condition-based, not calendar-based:** re-run this analysis weekly and let the heat-rate trend, not a fixed date, set the next wash.

## Limits

- Synthetic data only; thresholds are illustrative, not OEM or site limits.
- Daily averages only -- fast transients, start/stop events and trip data are not modelled.
- Diagnosis is rule-based and conservative; it supports, and does not replace, an engineer's judgement and the OEM manual.
