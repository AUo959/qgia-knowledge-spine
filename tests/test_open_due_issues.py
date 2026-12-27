from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import open_due_issues as odi  # noqa: E402
import score_forecasts as sf  # noqa: E402


class FakeGitHub:
    """An in-memory stand-in for the issues API."""

    def __init__(self, issues: Optional[List[Dict[str, Any]]] = None) -> None:
        self.issues = issues or []

    def __call__(self, method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Any:
        if method == "GET":
            page = int(path.rsplit("page=", 1)[1])
            return self.issues[(page - 1) * odi.PAGE_SIZE : page * odi.PAGE_SIZE]
        if method == "POST":
            issue = {**(body or {}), "number": len(self.issues) + 1, "state": "open"}
            self.issues.append(issue)
            return issue
        issue = self.issues[int(path.split("/")[1]) - 1]
        issue.update(body or {})
        return issue


class OpenDueIssuesTests(unittest.TestCase):
    def setUp(self) -> None:
        forecasts = sf.load_forecasts()
        self.due = sf.due_forecasts(forecasts, {}, sf.parse_time("2027-06-09T00:00:00Z"))

    def test_opens_one_issue_per_forecast_and_no_duplicates(self) -> None:
        github = FakeGitHub()
        self.assertEqual(len(odi.sync_issues(self.due, github)), 6)
        self.assertEqual(odi.sync_issues(self.due, github), [])
        self.assertEqual(len({issue["title"] for issue in github.issues}), 6)
        self.assertEqual(len(github.issues), 6)

    def test_reopens_an_issue_closed_without_an_outcome(self) -> None:
        github = FakeGitHub()
        odi.sync_issues(self.due, github)
        github.issues[0]["state"] = "closed"
        self.assertEqual(len(odi.sync_issues(self.due, github)), 1)
        self.assertEqual(github.issues[0]["state"], "open")
        self.assertEqual(len(github.issues), 6)

    def test_finds_existing_issues_beyond_the_first_page(self) -> None:
        old = [{"title": "old %d" % n, "number": n + 1, "state": "closed"} for n in range(odi.PAGE_SIZE)]
        github = FakeGitHub(old)
        odi.sync_issues(self.due, github)
        self.assertEqual(odi.sync_issues(self.due, github), [])

    def test_body_keeps_the_issued_wording_and_probability(self) -> None:
        for forecast in self.due:
            body = odi.issue_body(forecast)
            self.assertIn(forecast["row"]["scenario_label"], body)
            self.assertIn(str(forecast["row"]["probability"]), body)

    def test_nothing_due_makes_no_calls(self) -> None:
        def refuse(*_args: Any) -> Any:
            raise AssertionError("GitHub should not be called")

        self.assertEqual(odi.sync_issues([], refuse), [])


if __name__ == "__main__":
    unittest.main()
