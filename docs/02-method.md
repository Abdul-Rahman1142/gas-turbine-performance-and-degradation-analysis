# 02 — Method

## Data

Daily averages, 180 days, synthetic (seed 42, reproducible).
Columns are listed in `data/README.md`. The scenario is fixed in
`generate_data.py`: gradual fouling, a vibration event, a water
wash, and an exhaust-spread event. Because the scenario is seeded,
the diagnosis can be checked against known ground truth — that is
the point of synthetic data here.

## Pipeline

```
generate_data -> performance -> trends -> anomalies -> diagnosis -> report
```

Each stage is a separate module with its own tests, so a stage can
be read, tested, or replaced without touching the others.

## Baseline

The baseline is the median of the first 14 days, when the synthetic
machine is clean. "Current" is the median of the last 14 days.
Using medians (not means) keeps a single bad day from moving the
baseline. On real data, the baseline should be a known clean period
— after a wash or overhaul — not simply the first two weeks of a
file.

## Thresholds

All alarm thresholds in `anomalies.py` are illustrative estimates
for a generic machine. They are labelled as such in the code. On a
real machine they must be replaced with site/OEM limits, and the
tests must be updated to match.

## Confidence

Diagnosis confidence (0-1) is a judgement from how many
independent signals agree, not a probability. Two or more agreeing
signals are required before fouling is asserted; a single signal
alone is reported as a watch item, not a finding.
