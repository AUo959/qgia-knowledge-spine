from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import Any, Dict, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import score_forecasts as sf  # noqa: E402

DONBAS = "qgia.forecast.UKR_FRONTLINE_RUS_ADVANCE_DONBAS_90D.20260608T153300Z"
VENEZUELA = "qgia.forecast.VEN_STABILITY_MADURO_SUCCESSOR_CONSOLIDATES_180D.20260608T153300Z"
IRAN = [
    "qgia.forecast.IRN_REGIME_%s.20260608T153300Z" % name
    for name in (
        "H1_HARDLINE_SURVIVAL",
        "H2_MANAGED_TRANSITION",
        "H3_REVOLUTIONARY_COLLAPSE",
        "H4_FRAGMENTED_AUTHORITY",
    )
]


def outcome(forecast_id: str, observed: str, resolved_at: str = "2027-07-01T00:00:00Z") -> Dict[str, Any]:
    """Build a minimal outcome record."""
    value: Optional[int] = {"occurred": 1, "did_not_occur": 0}.get(observed)
    scoring: Dict[str, Any] = {"excluded_from_brier": value is None}
    if value is not None:
        scoring["binary_outcome"] = value
    return {
        "outcome_id": forecast_id.replace("qgia.forecast", "qgia.outcome"),
        "forecast_id": forecast_id,
        "resolved_at": resolved_at,
        "resolution_state": "ambiguous" if observed == "ambiguous" else "resolved",
        "observed_outcome": observed,
        "scoring": scoring,
    }


class ScoreForecastsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.forecasts = sf.load_forecasts()

    def report(self, *outcomes: Dict[str, Any]) -> Dict[str, Any]:
        as_of = sf.parse_time("2027-07-01T00:00:00Z")
        current = sf.current_outcomes(list(outcomes), self.forecasts, as_of)
        return sf.build_report(self.forecasts, current, as_of)

    def test_deadlines_of_the_issued_forecasts(self) -> None:
        self.assertEqual(sf.format_time(self.forecasts[DONBAS]["deadline"]), "2026-09-06T15:33:00Z")
        self.assertEqual(sf.format_time(self.forecasts[VENEZUELA]["deadline"]), "2026-12-05T15:33:00Z")
        for forecast_id in IRAN:
            self.assertEqual(sf.format_time(self.forecasts[forecast_id]["deadline"]), "2027-06-08T15:33:00Z")

    def test_month_windows_clamp_to_the_last_day(self) -> None:
        opened = sf.parse_time("2026-08-31T00:00:00Z")
        self.assertEqual(sf.format_time(sf.deadline_for(opened, "6m")), "2027-02-28T00:00:00Z")
        self.assertEqual(sf.format_time(sf.deadline_for(opened, "6-12m")), "2027-08-31T00:00:00Z")
        with self.assertRaises(sf.ScoringError):
            sf.deadline_for(opened, "soon")

    def test_due_lists_only_closed_windows_without_an_outcome(self) -> None:
        as_of = sf.parse_time("2026-12-27T00:00:00Z")
        due = sf.due_forecasts(self.forecasts, {}, as_of)
        self.assertEqual([f["forecast_id"] for f in due], [DONBAS, VENEZUELA])
        recorded = {DONBAS: outcome(DONBAS, "occurred"), VENEZUELA: outcome(VENEZUELA, "ambiguous")}
        self.assertEqual(sf.due_forecasts(self.forecasts, recorded, as_of), [])

    def test_ambiguous_outcome_is_listed_but_not_scored(self) -> None:
        report = self.report(outcome(DONBAS, "occurred"), outcome(VENEZUELA, "ambiguous"))
        self.assertEqual(report["summary"]["resolved_forecast_count"], 1)
        self.assertEqual(report["summary"]["team_brier_score"], 0.1521)
        self.assertEqual(report["summary"]["team_brier_skill_score"], 0.3916)
        self.assertEqual(report["summary"]["expected_calibration_error"], 0.39)
        self.assertTrue(any("Excluded" in line and "VEN_" in line for line in report["recommendations"]))

    def test_iran_set_scores_when_one_scenario_occurred(self) -> None:
        results = ["occurred"] + ["did_not_occur"] * 3
        report = self.report(*[outcome(i, r) for i, r in zip(IRAN, results)])
        self.assertEqual(report["summary"]["resolved_forecast_count"], 4)
        expected = (0.58**2 + 0.28**2 + 0.18**2 + 0.12**2) / 4
        self.assertAlmostEqual(report["summary"]["team_brier_score"], expected, places=4)

    def test_iran_set_rejects_no_winner_or_two_winners(self) -> None:
        for results in (["did_not_occur"] * 4, ["occurred"] * 2 + ["did_not_occur"] * 2):
            with self.assertRaises(sf.ScoringError):
                self.report(*[outcome(i, r) for i, r in zip(IRAN, results)])

    def test_later_outcome_record_supersedes(self) -> None:
        report = self.report(outcome(DONBAS, "did_not_occur"), outcome(DONBAS, "occurred"))
        self.assertEqual(report["summary"]["resolved_forecast_count"], 1)
        self.assertEqual(report["summary"]["team_brier_score"], 0.1521)

    def test_outcomes_recorded_after_as_of_are_ignored(self) -> None:
        records = [
            outcome(DONBAS, "occurred", "2026-10-01T00:00:00Z"),
            outcome(DONBAS, "did_not_occur", "2026-12-27T00:00:00Z"),
        ]
        before = sf.current_outcomes(records, self.forecasts, sf.parse_time("2026-09-10T00:00:00Z"))
        between = sf.current_outcomes(records, self.forecasts, sf.parse_time("2026-11-01T00:00:00Z"))
        self.assertEqual(before, {})
        self.assertEqual(between[DONBAS]["observed_outcome"], "occurred")

    def test_bad_outcomes_are_rejected(self) -> None:
        unmarked = outcome(VENEZUELA, "ambiguous")
        unmarked["scoring"] = {"excluded_from_brier": False}
        mismatch = outcome(DONBAS, "occurred")
        mismatch["scoring"]["binary_outcome"] = 0
        early = outcome(DONBAS, "did_not_occur", "2026-07-01T00:00:00Z")
        for bad in (unmarked, mismatch, early, outcome("qgia.forecast.NOPE", "occurred")):
            with self.assertRaises(sf.ScoringError):
                self.report(bad)

    def test_no_outcomes_gives_null_metrics(self) -> None:
        report = self.report()
        self.assertEqual(report["summary"]["resolved_forecast_count"], 0)
        self.assertIsNone(report["summary"]["team_brier_score"])


if __name__ == "__main__":
    unittest.main()
