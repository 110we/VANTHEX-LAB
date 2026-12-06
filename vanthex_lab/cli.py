from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import SimulationEngine
from .model import SimulationConfig


PRESETS: dict[str, dict[str, int | float]] = {
    "low": {"hosts": 8, "steps": 6, "spread": 0.15, "threshold": 4},
    "medium": {"hosts": 16, "steps": 10, "spread": 0.35, "threshold": 5},
    "high": {"hosts": 24, "steps": 12, "spread": 0.65, "threshold": 6},
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vanthex-lab",
        description="Run a safe, in-memory malware-behavior simulation."
    )
    parser.add_argument(
        "--preset",
        choices=sorted(PRESETS.keys()),
        help="optional simulation intensity preset (low, medium, high)",
    )
    parser.add_argument("--hosts", type=int, default=12, help="number of synthetic hosts")
    parser.add_argument("--steps", type=int, default=8, help="maximum simulation ticks")
    parser.add_argument("--spread", type=float, default=0.35, help="synthetic spread probability (0..1)")
    parser.add_argument("--threshold", type=int, default=5, help="defensive detection threshold")
    parser.add_argument("--seed", type=int, default=7, help="random seed for reproducibility")
    parser.add_argument("--report", type=Path, help="optional JSON report output path")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    preset = PRESETS.get(args.preset, {}) if args.preset else {}
    config = SimulationConfig(
        host_count=int(preset.get("hosts", args.hosts)),
        steps=int(preset.get("steps", args.steps)),
        spread_probability=float(preset.get("spread", args.spread)),
        detection_threshold=int(preset.get("threshold", args.threshold)),
        seed=args.seed,
    )
    try:
        report = SimulationEngine(config).run().to_dict()
    except ValueError as exc:
        print(f"configuration error: {exc}")
        return 2

    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.report:
        # Writes only the explicitly selected report file.
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
        print(f"report written: {args.report}")
    else:
        print(rendered)
    return 0
