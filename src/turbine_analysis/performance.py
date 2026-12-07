"""Performance calculations: heat rate and LHV electrical efficiency.

Definitions (energy balance, no vendor-specific assumptions)
------------------------------------------------------------
Heat rate is the fuel energy consumed per unit of electrical energy
produced:

    heat_rate (kJ/kWh) = fuel_energy (kJ/h) / electrical_energy (kWh/h)
                       = fuel_flow (kg/s) * LHV (MJ/kg) * 3600 / power (MW)

because 1 MW of fuel energy is 1 MJ/s, and 1 kWh = 3600 kJ.

LHV electrical efficiency is the inverse, expressed as a percentage:

    efficiency (%) = 3600 / heat_rate (kJ/kWh) * 100

All inputs must be positive numbers; anything else raises ValueError.
LHV is the lower heating value of the fuel (natural gas is typically
about 47-50 MJ/kg; the synthetic data in this repo uses 48 MJ/kg).
"""

from __future__ import annotations


def _check_positive(name: str, value: float) -> float:
    try:
        value = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a positive number, got {value!r}") from exc
    if value <= 0:
        raise ValueError(f"{name} must be positive, got {value}")
    return value


def heat_rate_kj_kwh(power_mw: float, fuel_flow_kg_s: float, fuel_lhv_mj_kg: float) -> float:
    """Return heat rate in kJ/kWh.

    Example (hand-checkable): 30 MW, 1.75 kg/s, LHV 48 MJ/kg
    -> 1.75 * 48 * 3600 / 30 = 10,080 kJ/kWh.
    """
    power = _check_positive("power_mw", power_mw)
    fuel = _check_positive("fuel_flow_kg_s", fuel_flow_kg_s)
    lhv = _check_positive("fuel_lhv_mj_kg", fuel_lhv_mj_kg)
    return fuel * lhv * 3600.0 / power


def lhv_efficiency_pct(heat_rate_kj_kwh: float) -> float:
    """Return LHV electrical efficiency in percent from a heat rate.

    Example: heat rate 10,080 kJ/kWh -> 3600 / 10080 * 100 = 35.71 %.
    """
    hr = _check_positive("heat_rate_kj_kwh", heat_rate_kj_kwh)
    return 3600.0 / hr * 100.0


def efficiency_from_power_and_fuel(
    power_mw: float, fuel_flow_kg_s: float, fuel_lhv_mj_kg: float
) -> float:
    """Return LHV efficiency (%) directly from power, fuel flow and LHV."""
    return lhv_efficiency_pct(heat_rate_kj_kwh(power_mw, fuel_flow_kg_s, fuel_lhv_mj_kg))


def fuel_flow_kg_s(power_mw: float, heat_rate_kj_kwh: float, fuel_lhv_mj_kg: float) -> float:
    """Return the fuel flow (kg/s) implied by a power output and heat rate.

    This is the inverse of :func:`heat_rate_kj_kwh`, used by the
    synthetic-data generator so generated rows are internally consistent.
    """
    power = _check_positive("power_mw", power_mw)
    hr = _check_positive("heat_rate_kj_kwh", heat_rate_kj_kwh)
    lhv = _check_positive("fuel_lhv_mj_kg", fuel_lhv_mj_kg)
    return power * hr / (lhv * 3600.0)


def degradation_pct(current: float, baseline: float) -> float:
    """Return percentage change of ``current`` relative to ``baseline``.

    Positive means the quantity rose (for heat rate, that is worse).
    """
    baseline = _check_positive("baseline", baseline)
    return (float(current) - baseline) / baseline * 100.0
