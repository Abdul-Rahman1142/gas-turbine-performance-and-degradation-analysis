# Examples

The worked example is the generated diagnostic report:

- [`../reports/sample_report.md`](../reports/sample_report.md)

It is produced by running the analysis on the synthetic data:

```bash
python tools/run_analysis.py
```

It shows baseline vs current heat rate and efficiency, the
degradation trend, the flagged events with dates, the root-cause
findings, and the maintenance recommendations including water-wash
timing. All numbers in it come from the synthetic data — see
[`../data/README.md`](../data/README.md).
