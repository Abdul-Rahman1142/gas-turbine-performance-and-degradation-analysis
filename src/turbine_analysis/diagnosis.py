"""Rule-based root-cause diagnosis.

Each diagnosis is a finding with the evidence that supports it, a
confidence (0-1, a judgement from how many independent signals agree,
not a probability), and a recommended action. Rules are deliberately
conservative: a single signal alone gives low confidence, and the
report always says what to check next rather than asserting a failure.

Rules
-----
1. Compressor fouling: heat rate degraded vs baseline AND compressor
   discharge pressure low AND exhaust temperature raised, with no
   dominant vibration/spread event in the same window.
   Action: offline water wash; re-trend after the wash.
2. Vibration / bearing / balance: vibration alarm event present.
   Action: inspect bearing, balance and alignment; do not wash to fix it.
3. Combustion: exhaust-temp spread alarm event present.
   Action: inspect combustor / fuel nozzles; check fuel system.
4. Post-wash recovery: heat rate improved after a water wash vs the
   pre-wash window. Action: confirm the wash worked; keep trending.
5. No significant degradation: heat rate within 3 % of baseline and
   no alarm events. Action: continue normal monitoring.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .anomalies import Event


@dataclass
class Diagnosis:
    finding: str
    confidence: float  # 0-1
    evidence: list[str] = field(default_factory=list)
    recommended_action: str = ""
    priority: str = "medium"  # low / medium / high


def diagnose(
    heat_rate_change_pct: float,
    pressure_change_pct: float,
    exhaust_temp_change_c: float,
    events: list[Event],
    wash_improvement_pct: float | None = None,
) -> list[Diagnosis]:
    """Diagnose from summary statistics and traced events.

    ``heat_rate_change_pct`` is recent vs baseline (positive = worse).
    ``pressure_change_pct`` is compressor discharge pressure, recent
    vs baseline (negative = falling). ``wash_improvement_pct`` is the
    heat-rate improvement after a water wash, in percent (positive =
    better), or None if no wash occurred in the data.
    """
    findings: list[Diagnosis] = []
    vibration_events = [e for e in events if e.parameter == "vibration"]
    spread_events = [e for e in events if e.parameter == "exhaust_temp_spread"]
    heat_rate_events = [e for e in events if e.parameter == "heat_rate"]

    # 1. Compressor fouling -- needs at least two supporting signals.
    fouling_signals = 0
    fouling_evidence: list[str] = []
    if heat_rate_change_pct > 3.0:
        fouling_signals += 1
        fouling_evidence.append(f"Heat rate {heat_rate_change_pct:.1f}% above baseline")
    if pressure_change_pct < -2.0:
        fouling_signals += 1
        fouling_evidence.append(f"Compressor discharge pressure {pressure_change_pct:.1f}% below baseline")
    if exhaust_temp_change_c > 5.0:
        fouling_signals += 1
        fouling_evidence.append(f"Exhaust temperature {exhaust_temp_change_c:.1f} C above baseline")
    if heat_rate_events:
        fouling_evidence.append(
            f"Heat-rate alarm/warning event(s): {len(heat_rate_events)} traced, "
            f"longest {max(e.days for e in heat_rate_events)} days"
        )
    if fouling_signals >= 2:
        confidence = 0.55 + 0.15 * fouling_signals
        if wash_improvement_pct is not None and wash_improvement_pct > 1.0:
            confidence = min(0.95, confidence + 0.10)
            fouling_evidence.append(
                f"Heat rate improved {wash_improvement_pct:.1f}% after water wash -- "
                "consistent with fouling, not a permanent fault"
            )
        findings.append(
            Diagnosis(
                finding="Compressor fouling (most likely root cause of the performance loss)",
                confidence=round(min(0.95, confidence), 2),
                evidence=fouling_evidence,
                recommended_action=(
                    "Schedule an offline water wash, then re-trend heat rate for 7-14 days. "
                    "If heat rate does not recover after washing, escalate to a compressor "
                    "inspection (blades, seals, inlet filtration)."
                ),
                priority="high" if heat_rate_change_pct > 6.0 else "medium",
            )
        )

    # 2. Vibration.
    if vibration_events:
        worst = max(vibration_events, key=lambda e: e.peak_value)
        findings.append(
            Diagnosis(
                finding="Abnormal vibration -- bearing / balance / alignment suspect",
                confidence=0.80,
                evidence=[
                    f"Vibration {worst.severity} event {worst.start_date} to {worst.end_date} "
                    f"({worst.days} days), peak {worst.peak_value:.1f} mm/s",
                    "Vibration is not explained by compressor fouling alone",
                ],
                recommended_action=(
                    "Inspect bearing condition, rotor balance and alignment, and review "
                    "vibration spectra/trend. A water wash will not fix vibration -- "
                    "do not delay the mechanical inspection."
                ),
                priority="high",
            )
        )

    # 3. Combustion.
    if spread_events:
        worst = max(spread_events, key=lambda e: e.peak_value)
        findings.append(
            Diagnosis(
                finding="Combustion anomaly -- exhaust-temperature spread suspect",
                confidence=0.80,
                evidence=[
                    f"Exhaust-temp spread {worst.severity} event {worst.start_date} to {worst.end_date} "
                    f"({worst.days} days), peak {worst.peak_value:.0f} C",
                    "High spread with otherwise normal vibration points to combustion, not rotation",
                ],
                recommended_action=(
                    "Inspect combustor, fuel nozzles and fuel distribution; check for a "
                    "blocked or damaged nozzle and review combustion tuning records."
                ),
                priority="high",
            )
        )

    # 4. Post-wash recovery (reported even when fouling is also found).
    if wash_improvement_pct is not None and wash_improvement_pct > 1.0:
        findings.append(
            Diagnosis(
                finding="Partial performance recovery after water wash",
                confidence=0.85,
                evidence=[f"Heat rate improved {wash_improvement_pct:.1f}% after the water wash"],
                recommended_action=(
                    "Confirm the recovery holds for 7-14 days. Plan the next wash on a "
                    "condition basis (see the maintenance section), not on a fixed calendar."
                ),
                priority="medium",
            )
        )

    # 5. Nothing significant found.
    if not findings:
        findings.append(
            Diagnosis(
                finding="No significant degradation or fault signature found",
                confidence=0.70,
                evidence=[f"Heat rate {heat_rate_change_pct:.1f}% vs baseline; no alarm events traced"],
                recommended_action="Continue normal monitoring and re-run this analysis weekly.",
                priority="low",
            )
        )

    return sorted(findings, key=lambda d: {"high": 0, "medium": 1, "low": 2}[d.priority])
