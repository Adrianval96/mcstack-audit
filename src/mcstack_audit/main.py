import os
import sys
import urllib.error
from pathlib import Path

from mcstack_audit.application import audit_prs
from mcstack_audit.cli import parse_args
from mcstack_audit.github import GitHubPullRequests
from mcstack_audit.html_report import render


def main() -> None:
    args = parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("audit: set GITHUB_TOKEN to a token that can read the repo's pull requests")
    try:
        report = audit_prs(GitHubPullRequests(token), args.repo, args.since, args.body_rules_since)
    except urllib.error.HTTPError as error:
        sys.exit(f"audit: GitHub API returned {error.code} for {error.url}")
    except urllib.error.URLError as error:
        sys.exit(f"audit: could not reach GitHub: {error.reason}")
    Path(args.out).write_text(render(report), encoding="utf-8")
    print(f"audit: {len(report.rows)} PRs written to {args.out}")
