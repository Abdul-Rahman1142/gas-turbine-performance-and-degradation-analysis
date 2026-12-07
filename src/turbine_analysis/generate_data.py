"""Synthetic daily gas-turbine operating data.

SYNTHETIC DATA ONLY. Nothing here is real plant data, real Aurelia
iA400 data, or data from any operating installation. The series is
generated deterministically (seed 42) so results are reproducible.

Scenario (a generic single-shaft gas turbine, ~30 MW class):
- Days 0-119: gradual compressor fouling. Heat rate rises and
  efficiency falls steadily; compressor discharge pressure falls.
- Days 90-96: a vibration event (bearing/balance suspect).
- Day 120: an offline water wash. It partially restores performance
  (fouling is not fully removed, and it starts to rebuild).
- Days 140-147: an exhaust-temperature spread event (combustion suspect).
- Days 121-179: fouling rebuilds more slowly after the wash.

Columns are the daily averages a digitalization engineer would
actually trend: ambient temperature, load/power, fuel flow and LHV,
exhaust temperature and spread, compressor discharge pressure, and
vibration, plus the derived heat rate and LHV efficiency.
"""

from __future__ import annotations

import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

from .performance import fuel_flow_kg_s, heat_rate_kj_kwh, lhv_efficiency_pct

DAYS = 180
START_DATE = date(2026, 1, 1)
SEED = 42

# Seeded scenario boundaries (0-based day index).
VIBRATION_EVENT = (90, 96)   # inclusive
WATER_WASH_DAY = 120         # wash performed on this day
SPREAD_EVENT = (140, 147)    # inclusive

BASE_HEAT_RATE = 10_200.0    # kJ/kWh, clean-machine baseline (illustrative)
FUEL_LHV = 48.0              # MJ/kg, natural gas (illustrative)
RATED_POWER_MW = 30.0

COLUMNS = [
    "date",
    "ambient_temp_c",
    "load_mw",
    "power_mw",
    "fuel_flow_kg_s",
    "fuel_lhv_mj_kg",
    "exhaust_temp_c",
    "exhaust_temp_spread_c",
    "compressor_discharge_pressure_kpa",
    "vibration_mm_s",
    "heat_rate_kj_kwh",
    "lhv_efficiency_pct",
    "event",
]


def fouling_factor(day: int) -> float:
    """Compressor-fouling factor (0 = clean). Partially reset by the wash."""
    if day < WATER_WASH_DAY:
        return min(0.084, day * 0.00070)
    days_since_wash = day - WATER_WASH_DAY
    return 0.015 + days_since_wash * 0.00040


def generate_rows(days: int = DAYS, seed: int = SEED, start: date = START_DATE) -> list[dict]:
    """Generate ``days`` of deterministic synthetic daily rows."""
    rng = random.Random(seed)
    rows: list[dict] = []
    for day in range(days):
        current = start + timedelta(days=day)
        fouling = fouling_factor(day)

        # Ambient temperature: seasonal sine + daily noise.
        ambient = 18.0 + 9.0 * math.sin(2 * math.pi * day / 180.0) + rng.uniform(-3.0, 3.0)
        # Load varies day to day; power falls slightly as fouling grows.
        load = RATED_POWER_MW * rng.uniform(0.88, 1.00)
        power = load * (1.0 - fouling * 0.5)

        # Heat rate rises with fouling (and slightly with hot ambient air).
        heat_rate = (
            BASE_HEAT_RATE
            + fouling * 11_000.0
            + max(0.0, ambient - 25.0) * 18.0
            + rng.uniform(-90.0, 90.0)
        )
        fuel = fuel_flow_kg_s(power, heat_rate, FUEL_LHV)
        # Re-derive via the performance module so rows are self-consistent.
        heat_rate = heat_rate_kj_kwh(power, fuel, FUEL_LHV)
        efficiency = lhv_efficiency_pct(heat_rate)

        exhaust_temp = (
            535.0 + fouling * 250.0 + max(0.0, ambient - 20.0) * 0.6 + rng.uniform(-6.0, 6.0)
        )
        spread = 12.0 + fouling * 40.0 + rng.uniform(-3.0, 3.0)
        pressure = 1150.0 * (1.0 - fouling * 0.8) + rng.uniform(-8.0, 8.0)
        vibration = 2.2 + rng.uniform(-0.4, 0.4)

        event = ""
        if VIBRATION_EVENT[0] <= day <= VIBRATION_EVENT[1]:
            vibration += 5.0 + rng.uniform(0.0, 1.0)
            event = "vibration_event"
        if day == WATER_WASH_DAY:
            event = "water_wash"
        if SPREAD_EVENT[0] <= day <= SPREAD_EVENT[1]:
            spread += 30.0 + rng.uniform(0.0, 5.0)
            exhaust_temp += 8.0
            event = "combustion_spread_event" if not event else event + ";combustion_spread_event"

        rows.append(
            {
                "date": current.isoformat(),
                "ambient_temp_c": round(ambient, 1),
                "load_mw": round(load, 2),
                "power_mw": round(power, 2),
                "fuel_flow_kg_s": round(fuel, 3),
                "fuel_lhv_mj_kg": FUEL_LHV,
                "exhaust_temp_c": round(exhaust_temp, 1),
                "exhaust_temp_spread_c": round(spread, 1),
                "compressor_discharge_pressure_kpa": round(pressure, 1),
                "vibration_mm_s": round(vibration, 2),
                "heat_rate_kj_kwh": round(heat_rate, 0),
                "lhv_efficiency_pct": round(efficiency, 2),
                "event": event,
            }
        )
    return rows


def write_csv(rows: list[dict], path: str | Path) -> Path:
    """Write rows to CSV with the canonical column order."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def load_csv(path: str | Path) -> list[dict]:
    """Load a generated CSV, converting numeric columns to floats."""
    numeric = set(COLUMNS) - {"date", "event"}
    rows: list[dict] = []
    with Path(path).open(newline="") as handle:
        for row in csv.DictReader(handle):
            for key in numeric:
                row[key] = float(row[key])
            rows.append(row)
    return rows
