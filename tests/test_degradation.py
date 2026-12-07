"""Tests for trend / degradation detection on synthetic data."""

import unittest

from turbine_analysis.generate_data import generate_rows
from turbine_analysis.trends import (
    baseline_stats,
    degradation_vs_baseline,
    linear_slope,
    recent_stats,
    rolling_average,
)


class TestTrends(unittest.TestCase):
    def test_rolling_average(self):
        self.assertEqual(rolling_average([1, 2, 3, 4], 2), [1.0, 1.5, 2.5, 3.5])
        self.assertEqual(rolling_average([5, 5, 5], 1), [5.0, 5.0, 5.0])

    def test_slope_detects_rising_heat_rate(self):
        # A steadily rising series must have a positive slope.
        self.assertGreater(linear_slope([100, 101, 102, 103, 104]), 0)
        self.assertAlmostEqual(linear_slope([100, 101, 102, 103, 104]), 1.0)
        self.assertAlmostEqual(linear_slope([10, 10, 10, 10]), 0.0)

    def test_baseline_and_recent(self):
        values = list(range(1, 29))  # 1..28
        self.assertEqual(baseline_stats(values, 14)["median"], 7.5)
        self.assertEqual(recent_stats(values, 14)["median"], 21.5)

    def test_synthetic_data_degrades_before_wash(self):
        rows = generate_rows()
        self.assertEqual(len(rows), 180)
        heat_rates = [r["heat_rate_kj_kwh"] for r in rows]
        # Before the wash (day 120) heat rate is well above baseline.
        pre_wash = degradation_vs_baseline(heat_rates[:120])
        self.assertGreater(pre_wash["change_pct"], 5.0)
        # Efficiency falls as heat rate rises.
        eff = [r["lhv_efficiency_pct"] for r in rows]
        self.assertLess(eff[100], eff[5])

    def test_water_wash_improves_performance(self):
        rows = generate_rows()
        heat_rates = [r["heat_rate_kj_kwh"] for r in rows]
        before = sorted(heat_rates[106:120])[7]  # median, 14 days before wash
        after = sorted(heat_rates[121:135])[7]   # median, 14 days after wash
        self.assertLess(after, before)
        improvement = (before - after) / before * 100.0
        self.assertGreater(improvement, 1.0)

    def test_vibration_and_spread_events_present(self):
        rows = generate_rows()
        vib = [r["vibration_mm_s"] for r in rows]
        self.assertGreater(max(vib[90:97]), 7.0)
        self.assertLess(max(vib[0:14]), 4.0)
        spread = [r["exhaust_temp_spread_c"] for r in rows]
        self.assertGreater(max(spread[140:148]), 35.0)


if __name__ == "__main__":
    unittest.main()
