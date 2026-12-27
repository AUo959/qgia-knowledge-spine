#!/usr/bin/env python3
"""Keep one GitHub issue open for each forecast that is due and has no outcome.

    python3 scripts/open_due_issues.py --outcomes PATH --dry-run

Needs the gh command line tool, with GITHUB_REPOSITORY and GH_TOKEN set.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from knowledge_contract import parse_jsonl
from score_forecasts import current_outcomes, due_forecasts, format_time, load_forecasts, parse_time

LABEL = "forecast-due"
POLICY = "policies/resolution-policy.md"
PAGE_SIZE = 100

Api = Callable[..., Any]


def gh_api(method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Any:
    """Call the GitHub REST API for this repository."""
    url = "repos/%s/%s" % (os.environ["GITHUB_REPOSITORY"], path)
    command = ["gh", "api", "--method", method, url]
    if body is not None:
        command += ["--input", "-"]
    payload = None if body is None else json.dumps(body)
    result = subprocess.run(command, input=payload, text=True, stdout=subprocess.PIPE, check=True)
    return json.loads(result.stdout)


def issue_title(forecast: Dict[str, Any]) -> str:
    """Return the title that identifies the issue for a forecast."""
    return "Forecast due: %s" % forecast["forecast_id"]


def issue_body(forecast: Dict[str, Any]) -> str:
    """Describe the forecast as issued and what is needed."""
    row = forecast["row"]
    return "\n".join(
        [
            "This forecast's window has closed and no outcome is recorded.",
            "",
            "- **Forecast:** %s" % row["scenario_label"],
            "- **Theater:** %s" % row["theater"],
            "- **Probability:** %s" % row["probability"],
            "- **Issued:** %s" % format_time(forecast["opened"]),
            "- **Window closed:** %s" % format_time(forecast["deadline"]),
            "",
            "Record the outcome in the qgia-knowledge-library outcome ledger, following `%s`." % POLICY,
            "Then rebuild the calibration report and close this issue.",
            "If it is closed with no outcome recorded, the next check reopens it.",
        ]
    )


def existing_issues(api: Api) -> Dict[str, Dict[str, Any]]:
    """Return labelled issues by title, open or closed, preferring an open one."""
    found: Dict[str, Dict[str, Any]] = {}
    page = 1
    while True:
        batch = api("GET", "issues?state=all&labels=%s&per_page=%d&page=%d" % (LABEL, PAGE_SIZE, page))
        for issue in batch:
            known = found.get(issue["title"])
            if known is None or known["state"] != "open":
                found[issue["title"]] = issue
        if len(batch) < PAGE_SIZE:
            return found
        page += 1


def sync_issues(due: List[Dict[str, Any]], api: Api) -> List[str]:
    """Open or reopen an issue for each due forecast, and report what changed."""
    if not due:
        return []
    issues = existing_issues(api)
    changes = []
    for forecast in due:
        title = issue_title(forecast)
        issue = issues.get(title)
        if issue is None:
            api("POST", "issues", {"title": title, "body": issue_body(forecast), "labels": [LABEL]})
            changes.append("opened: %s" % title)
        elif issue["state"] != "open":
            api("PATCH", "issues/%d" % issue["number"], {"state": "open"})
            changes.append("reopened: %s" % title)
    return changes


def main(argv: Optional[List[str]] = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--outcomes", type=Path, required=True, help="library outcome-ledger.jsonl")
    parser.add_argument("--as-of", type=parse_time, default=datetime.now(timezone.utc), help="ISO-8601 time")
    parser.add_argument("--dry-run", action="store_true", help="print the issues without contacting GitHub")
    args = parser.parse_args(argv)

    forecasts = load_forecasts()
    outcomes = current_outcomes(parse_jsonl(args.outcomes), forecasts, args.as_of)
    due = due_forecasts(forecasts, outcomes, args.as_of)
    print("%d forecast(s) need an outcome." % len(due))
    if args.dry_run:
        for forecast in due:
            print("\n%s\n\n%s" % (issue_title(forecast), issue_body(forecast)))
        return 0
    for change in sync_issues(due, gh_api):
        print(change)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
