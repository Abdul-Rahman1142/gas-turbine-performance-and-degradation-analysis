"""Tests for performance calculations -- hand-checkable values."""

import unittest

from turbine_analysis.performance import (
    degradation_pct,
    efficiency_from_power_and_fuel,
    fuel_flow_kg_s,
    heat_rate_kj_kwh,
    lhv_efficiency_pct,
)


class TestPerformance(unittest.TestCase):
    def test_heat_rate_hand_checkable(self):
        # 1.75 kg/s * 48 MJ/kg * 3600 / 30 MW = 10,080 kJ/kWh.
        self.assertAlmostEqual(heat_rate_kj_kwh(30.0, 1.75, 48.0), 10_080.0, places=6)

    def test_efficiency_from_heat_rate(self):
        # 3600 / 10,080 * 100 = 35.714...%.
        self.assertAlmostEqual(lhv_efficiency_pct(10_080.0), 35.7142857, places=4)

    def test_efficiency_direct(self):
        self.assertAlmostEqual(
            efficiency_from_power_and_fuel(30.0, 1.75, 48.0), 35.7142857, places=4
        )

    def test_fuel_flow_inverse(self):
        # Inverse of the heat-rate formula: 30 * 10,080 / (48 * 3600) = 1.75 kg/s.
        self.assertAlmostEqual(fuel_flow_kg_s(30.0, 10_080.0, 48.0), 1.75, places=6)
        # Round trip: fuel -> heat rate -> fuel.
        fuel = fuel_flow_kg_s(25.0, 11_000.0, 48.0)
        self.assertAlmostEqual(heat_rate_kj_kwh(25.0, fuel, 48.0), 11_000.0, places=6)

    def test_higher_heat_rate_means_lower_efficiency(self):
        self.assertLess(lhv_efficiency_pct(11_000.0), lhv_efficiency_pct(10_000.0))

    def test_degradation_pct(self):
        self.assertAlmostEqual(degradation_pct(11_000.0, 10_000.0), 10.0)
        self.assertAlmostEqual(degradation_pct(9_500.0, 10_000.0), -5.0)

    def test_invalid_inputs_raise(self):
        for bad in (0, -30.0):
            with self.assertRaises(ValueError):
                heat_rate_kj_kwh(bad, 1.75, 48.0)
            with self.assertRaises(ValueError):
                heat_rate_kj_kwh(30.0, bad, 48.0)
        with self.assertRaises(ValueError):
            lhv_efficiency_pct(0)


if __name__ == "__main__":
    unittest.main()
