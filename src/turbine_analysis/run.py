"""CLI entry point: python -m turbine_analysis.run

Generates the synthetic dataset if it is missing, runs the analysis,
and writes reports/sample_report.md. Prints a short summary to stdout.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Allow running from a checkout without installing the package:
# `python -m turbine_analysis.run` from the repo root, or from src/.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from turbine_analysis.generate_data import generate_rows, load_csv, write_csv  # noqa: E402
from turbine_analysis.report import analyse, render_markdown  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Gas-turbine performance and degradation analysis (synthetic data only).")
    parser.add_argument("--days", type=int, default=180, help="days of synthetic data to generate (default 180)")
    parser.add_argument("--seed", type=int, default=42, help="random seed for reproducible synthetic data (default 42)")
    parser.add_argument("--regenerate", action="store_true", help="regenerate the CSV even if it already exists")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent.parent,
                        help="repo root (default: auto-detected)")
    args = parser.parse_args(argv)

    root = args.root
    data_path = root / "data" / "synthetic_turbine_data.csv"
    report_path = root / "reports" / "sample_report.md"

    if args.regenerate or not data_path.exists():
        rows = generate_rows(days=args.days, seed=args.seed)
        write_csv(rows, data_path)
        print(f"Generated synthetic data: {data_path} ({len(rows)} rows)")
    else:
        print(f"Using existing data: {data_path}")

    rows = load_csv(data_path)
    result = analyse(rows)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_markdown(result))
    print(f"Wrote report: {report_path}")

    hr, eff = result["heat_rate"], result["efficiency"]
    print(f"Baseline heat rate: {hr['baseline_median']:.0f} kJ/kWh, current: {hr['recent_median']:.0f} kJ/kWh ({hr['change_pct']:+.1f}%)")
    print(f"Baseline LHV efficiency: {eff['baseline_median']:.2f}%, current: {eff['recent_median']:.2f}% ({eff['change_pct']:+.1f}%)")
    print(f"Alarms: {len(result['alarms'])} flags, {len(result['events'])} traced events")
    for diag in result["diagnoses"]:
        print(f"- {diag.finding} (confidence {diag.confidence:.2f}, {diag.priority})")
    if result["wash_date"]:
        print(f"Water wash {result['wash_date']}: heat rate improved {result['wash_improvement_pct']:.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
