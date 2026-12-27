#!/usr/bin/env python3
"""Score issued forecasts against adjudicated outcomes.

The forecast ledger is read and never written. Outcomes come from the
qgia-knowledge-library outcome ledger. Rules: policies/resolution-policy.md.

    python3 scripts/score_forecasts.py due
    python3 scripts/score_forecasts.py report --write
"""
from __future__ import annotations

import argparse
import calendar
import json
import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from knowledge_contract import REPO_ROOT, SOURCE_REPO, parse_jsonl

FORECASTS = Path("data/forecast-ledger.jsonl")
CONTRACT_FORECASTS = Path("data/forecasts/forecast-ledger.jsonl")
REPORT = Path("data/calibration/calibration-report.json")
DEFAULT_OUTCOMES = REPO_ROOT.parent / "qgia-knowledge-library/data/truth/outcome-ledger.jsonl"

WINDOW_RE = re.compile(r"^(?:\d+-)?(\d+)([dm])$")
BINARY_VALUES = {"occurred": 1, "did_not_occur": 0}
# A forecaster who always says 50% scores 0.25, whatever happens.
REFERENCE_BRIER = 0.25
ECE_BINS = 10


class ScoringError(ValueError):
    """Raised when the ledgers cannot be scored as they stand."""


def parse_time(value: str) -> datetime:
    """Parse an ISO-8601 timestamp as an aware UTC datetime."""
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ScoringError("timestamp has no time zone: %s" % value)
    return parsed.astimezone(timezone.utc)


def format_time(value: datetime) -> str:
    """Format a UTC datetime the way the ledgers do."""
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def deadline_for(opened: datetime, window: str) -> datetime:
    """Return the end of a forecast window such as 0-90d or 12m."""
    match = WINDOW_RE.match(window)
    if not match:
        raise ScoringError("unsupported forecast window: %r" % window)
    amount = int(match.group(1))
    if match.group(2) == "d":
        return opened + timedelta(days=amount)
    years, month_index = divmod(opened.month - 1 + amount, 12)
    year, month = opened.year + years, month_index + 1
    day = min(opened.day, calendar.monthrange(year, month)[1])
    return opened.replace(year=year, month=month, day=day)


def forecast_id_for(row: Dict[str, Any]) -> str:
    """Derive the stable forecast_id for a ledger row, which carries none."""
    opened = parse_time(row["timestamp"])
    return "qgia.forecast.%s.%s" % (row["scenario_id"], opened.strftime("%Y%m%dT%H%M%SZ"))


def load_forecasts(root: Path = REPO_ROOT) -> Dict[str, Dict[str, Any]]:
    """Load every issued forecast, keyed by forecast_id."""
    if parse_jsonl(root / CONTRACT_FORECASTS):
        raise ScoringError("%s now has records, which this scorer does not read yet" % CONTRACT_FORECASTS)
    forecasts: Dict[str, Dict[str, Any]] = {}
    for row in parse_jsonl(root / FORECASTS):
        opened = parse_time(row["timestamp"])
        forecast_id = forecast_id_for(row)
        if forecast_id in forecasts:
            raise ScoringError("duplicate forecast: %s" % forecast_id)
        probability = row["probability"]
        if not 0 <= probability <= 1:
            raise ScoringError("probability out of range: %s" % forecast_id)
        forecasts[forecast_id] = {
            "forecast_id": forecast_id,
            "row": row,
            "probability": probability,
            "opened": opened,
            "deadline": deadline_for(opened, row["window"]),
        }
    return forecasts


def binary_value(outcome: Dict[str, Any]) -> Optional[int]:
    """Return 1 or 0 for a scoreable outcome, or None when it is excluded."""
    outcome_id = outcome["outcome_id"]
    scoring = outcome["scoring"]
    if scoring["excluded_from_brier"]:
        return None
    observed = outcome["observed_outcome"]
    if observed == "ambiguous" or outcome["resolution_state"] != "resolved":
        raise ScoringError("%s is not resolved, so it must be excluded from Brier" % outcome_id)
    value = scoring.get("binary_outcome")
    if value not in (0, 1) or value != BINARY_VALUES.get(observed, value):
        raise ScoringError("%s has a binary_outcome that does not match %s" % (outcome_id, observed))
    return value


def current_outcomes(
    outcomes: List[Dict[str, Any]], forecasts: Dict[str, Dict[str, Any]], as_of: datetime
) -> Dict[str, Dict[str, Any]]:
    """Return the outcome per forecast known at as_of; a later ledger line supersedes."""
    current: Dict[str, Dict[str, Any]] = {}
    for outcome in outcomes:
        forecast = forecasts.get(outcome["forecast_id"])
        if forecast is None:
            raise ScoringError("%s refers to an unknown forecast" % outcome["outcome_id"])
        resolved_at = parse_time(outcome["resolved_at"])
        if resolved_at > as_of:
            continue
        if resolved_at < forecast["deadline"] and outcome["observed_outcome"] == "did_not_occur":
            raise ScoringError("%s says did_not_occur before the window closed" % outcome["outcome_id"])
        current[outcome["forecast_id"]] = outcome
    return current


def due_forecasts(
    forecasts: Dict[str, Dict[str, Any]], outcomes: Dict[str, Dict[str, Any]], as_of: datetime
) -> List[Dict[str, Any]]:
    """List forecasts whose window has closed with no outcome recorded."""
    overdue = [f for key, f in forecasts.items() if key not in outcomes and f["deadline"] <= as_of]
    return sorted(overdue, key=lambda f: f["deadline"])


def score(forecasts: Dict[str, Dict[str, Any]], outcomes: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Attach the outcome and Brier score to each scoreable forecast."""
    scored = []
    for forecast_id, outcome in outcomes.items():
        value = binary_value(outcome)
        if value is None:
            continue
        forecast = forecasts[forecast_id]
        brier = (forecast["probability"] - value) ** 2
        scored.append({**forecast, "outcome": outcome, "value": value, "brier": brier})
    check_exclusive_sets(forecasts, scored)
    return scored


def check_exclusive_sets(forecasts: Dict[str, Dict[str, Any]], scored: List[Dict[str, Any]]) -> None:
    """Require one winner in each set of mutually exclusive scenarios."""

    def set_key(forecast: Dict[str, Any]) -> tuple:
        row = forecast["row"]
        return row["timestamp"], row["theater"], row["window"]

    values: Dict[tuple, List[int]] = defaultdict(list)
    sizes: Dict[tuple, int] = defaultdict(int)
    for forecast in forecasts.values():
        if forecast["row"]["distribution_type"] == "dirichlet_component":
            sizes[set_key(forecast)] += 1
    for item in scored:
        if item["row"]["distribution_type"] == "dirichlet_component":
            values[set_key(item)].append(item["value"])
    for key, results in values.items():
        complete = len(results) == sizes[key]
        if sum(results) > 1 or (complete and sum(results) != 1):
            raise ScoringError("exclusive scenario set %s must have exactly one that occurred" % (key,))


def mean(values: List[float]) -> float:
    """Return the arithmetic mean."""
    return sum(values) / len(values)


def calibration_error(scored: List[Dict[str, Any]]) -> float:
    """Return the expected calibration error over ten equal bins."""
    bins: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for item in scored:
        bins[min(int(item["probability"] * ECE_BINS), ECE_BINS - 1)].append(item)
    gaps = [abs(sum(i["probability"] - i["value"] for i in members)) for members in bins.values()]
    return sum(gaps) / len(scored)


def build_slices(scored: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Summarise scored forecasts by theater and window."""
    groups: Dict[tuple, List[Dict[str, Any]]] = defaultdict(list)
    for item in scored:
        groups[(item["row"]["theater"], item["row"]["window"])].append(item)
    return [
        {
            "slice_id": re.sub(r"[^A-Za-z0-9_.:-]", "-", "%s.%s" % (theater, window)),
            "domain": theater,
            "horizon_bucket": window,
            "resolved_forecast_count": len(items),
            "brier_score": round(mean([i["brier"] for i in items]), 4),
            "expected_calibration_error": round(calibration_error(items), 4),
            "overconfidence_index": round(mean([i["probability"] - i["value"] for i in items]), 4),
        }
        for (theater, window), items in sorted(groups.items())
    ]


def describe(scored: List[Dict[str, Any]], outcomes: Dict[str, Dict[str, Any]]) -> List[str]:
    """Name the outcome records behind the report, scored and excluded."""
    lines = [
        "Scored: %s at p=%s, %s, Brier %.4f."
        % (i["outcome"]["outcome_id"], i["probability"], i["outcome"]["observed_outcome"], i["brier"])
        for i in scored
    ]
    lines += [
        "Excluded from Brier: %s, %s." % (o["outcome_id"], o["observed_outcome"])
        for o in outcomes.values()
        if o["scoring"]["excluded_from_brier"]
    ]
    lines.append("Skill compares with always forecasting 50% (Brier 0.25), floored at -1.")
    if len(scored) < 30:
        lines.append("Sample of %d: too small to judge calibration or rebase priors." % len(scored))
    return lines


def build_report(
    forecasts: Dict[str, Dict[str, Any]], outcomes: Dict[str, Dict[str, Any]], as_of: datetime
) -> Dict[str, Any]:
    """Build the calibration report from the current outcomes."""
    scored = score(forecasts, outcomes)
    brier = mean([i["brier"] for i in scored]) if scored else None
    return {
        "schema_version": 1,
        "artifact_type": "calibration_report",
        "report_id": "qgia.calibration.%s" % as_of.strftime("%Y-%m-%d"),
        "generated_at": format_time(as_of),
        "producer": SOURCE_REPO,
        "sample_window": {
            "start": format_time(min((i["opened"] for i in scored), default=as_of)),
            "end": format_time(max((i["deadline"] for i in scored), default=as_of)),
        },
        "summary": {
            "resolved_forecast_count": len(scored),
            "team_brier_score": None if brier is None else round(brier, 4),
            "team_brier_skill_score": None if brier is None else round(max(-1.0, 1 - brier / REFERENCE_BRIER), 4),
            "expected_calibration_error": round(calibration_error(scored), 4) if scored else None,
        },
        "slices": build_slices(scored),
        "adjustments": [],
        "recommendations": describe(scored, outcomes),
    }


def main(argv: Optional[List[str]] = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("due", "report"))
    parser.add_argument("--outcomes", type=Path, default=DEFAULT_OUTCOMES, help="library outcome-ledger.jsonl")
    parser.add_argument("--as-of", type=parse_time, default=datetime.now(timezone.utc), help="ISO-8601 time")
    parser.add_argument("--write", action="store_true", help="write the calibration report")
    args = parser.parse_args(argv)

    forecasts = load_forecasts()
    outcomes = current_outcomes(parse_jsonl(args.outcomes), forecasts, args.as_of)
    if args.command == "due":
        overdue = due_forecasts(forecasts, outcomes, args.as_of)
        for forecast in overdue:
            print("%s closed %s" % (forecast["forecast_id"], format_time(forecast["deadline"])))
        print("%d forecast(s) need an outcome." % len(overdue))
        return 1 if overdue else 0

    text = json.dumps(build_report(forecasts, outcomes, args.as_of), indent=2) + "\n"
    if args.write:
        (REPO_ROOT / REPORT).write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
