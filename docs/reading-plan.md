# Reading plan

Read in this order:

1. `README.md` — what the project does and its limits.
2. `docs/01-overview.md` — the problem.
3. `docs/02-method.md` — data, baseline, thresholds, confidence.
4. `docs/03-performance-calculation.md` — heat rate and LHV efficiency.
5. `docs/04-degradation-and-diagnosis.md` — degradation, alarms, diagnosis rules.
6. `docs/05-maintenance.md` — condition-based water washing.
7. `reports/sample_report.md` — the generated report (the output).
8. `src/turbine_analysis/` — the code, in pipeline order:
   `generate_data.py`, `performance.py`, `trends.py`,
   `anomalies.py`, `diagnosis.py`, `report.py`, `run.py`.
9. `tests/` — what is checked, and the hand-checkable values.
