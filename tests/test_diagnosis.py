"""Tests for anomaly tracing and rule-based diagnosis."""

import unittest

from turbine_analysis.anomalies import check_row, trace_events
from turbine_analysis.diagnosis import diagnose
from turbine_analysis.generate_data import generate_rows
from turbine_analysis.report import analyse


def _row(**overrides):
    base = {
        "date": "2026-01-01",
        "heat_rate_kj_kwh": 10_200.0,
        "vibration_mm_s": 2.2,
        "exhaust_temp_spread_c": 12.0,
        "exhaust_temp_c": 535.0,
    }
    base.update(overrides)
    return base


class TestAnomalies(unittest.TestCase):
    def test_clean_row_triggers_nothing(self):
        self.assertEqual(check_row(_row(), 10_200.0), [])

    def test_heat_rate_warning_and_alarm(self):
        warn = check_row(_row(heat_rate_kj_kwh=10_200 * 1.04), 10_200.0)
        self.assertEqual([(a.parameter, a.severity) for a in warn], [("heat_rate", "warning")])
        alarm = check_row(_row(heat_rate_kj_kwh=10_200 * 1.08), 10_200.0)
        self.assertEqual([(a.parameter, a.severity) for a in alarm], [("heat_rate", "alarm")])

    def test_vibration_alarm(self):
        alarms = check_row(_row(vibration_mm_s=8.0), 10_200.0)
        self.assertIn(("vibration", "alarm"), [(a.parameter, a.severity) for a in alarms])

    def test_events_group_consecutive_days(self):
        rows = generate_rows()
        baseline = sorted(r["heat_rate_kj_kwh"] for r in rows[:14])[7]
        alarms = []
        for row in rows:
            alarms.extend(check_row(row, baseline))
        events = trace_events(alarms)
        self.assertGreater(len(events), 0)
        vib = [e for e in events if e.parameter == "vibration"]
        # The 7-day vibration event splits by severity: day 1 is a
        # warning (6.96 mm/s), days 2-7 are alarms.
        total_vib_days = sum(e.days for e in vib if "2026-04-01" <= e.start_date <= "2026-04-07")
        self.assertEqual(total_vib_days, 7)
        self.assertTrue(any(e.start_date == "2026-04-02" and e.days == 6 and e.severity == "alarm" for e in vib),
                        f"expected a 6-day vibration alarm starting 2026-04-02, got {vib}")


class TestDiagnosis(unittest.TestCase):
    def test_fouling_rule_needs_two_signals(self):
        # One signal alone is not enough.
        self.assertFalse(any("fouling" in d.finding for d in diagnose(4.0, 0.0, 0.0, [])))
        # Heat rate + falling discharge pressure = fouling.
        found = diagnose(7.0, -4.0, 8.0, [])
        self.assertTrue(any("fouling" in d.finding for d in found))
        self.assertIn("water wash", found[0].recommended_action.lower())

    def test_vibration_rule(self):
        rows = generate_rows()
        result = analyse(rows)
        found = [d for d in result["diagnoses"] if "vibration" in d.finding.lower()]
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].priority, "high")
        self.assertIn("water wash will not fix", found[0].recommended_action.lower())

    def test_combustion_rule(self):
        rows = generate_rows()
        result = analyse(rows)
        found = [d for d in result["diagnoses"] if "combustion" in d.finding.lower()]
        self.assertEqual(len(found), 1)
        self.assertIn("fuel nozzle", found[0].recommended_action.lower())

    def test_clean_data_says_no_degradation(self):
        found = diagnose(1.0, 0.0, 0.0, [])
        self.assertEqual(len(found), 1)
        self.assertIn("No significant degradation", found[0].finding)

    def test_full_analysis_finds_all_three_findings(self):
        rows = generate_rows()
        result = analyse(rows)
        text = " ".join(d.finding for d in result["diagnoses"]).lower()
        self.assertIn("fouling", text)
        self.assertIn("vibration", text)
        self.assertIn("combustion", text)
        self.assertIsNotNone(result["wash_date"])
        self.assertGreater(result["wash_improvement_pct"], 1.0)


if __name__ == "__main__":
    unittest.main()
