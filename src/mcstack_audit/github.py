import json
import re
import urllib.request
from datetime import date, datetime

from mcstack_audit.domain import PullRequest

API = "https://api.github.com"


class GitHubPullRequests:
    def __init__(self, token: str) -> None:
        self._token = token

    def merged_since(self, repo: str, since: date) -> list[PullRequest]:
        prs = []
        url = f"{API}/repos/{repo}/pulls?state=closed&sort=updated&direction=desc&per_page=100"
        for item in self._pages(url):
            if _day(item["updated_at"]) < since:
                break
            if item["merged_at"] and _day(item["merged_at"]) >= since:
                prs.append(_pull_request(item))
        return prs

    def _pages(self, url: str | None):
        while url:
            request = urllib.request.Request(url, headers={
                "Authorization": f"Bearer {self._token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            })
            with urllib.request.urlopen(request, timeout=30) as response:
                yield from json.load(response)
                match = re.search(r'<([^>]+)>;\s*rel="next"', response.headers.get("Link", ""))
            url = match.group(1) if match else None


def _pull_request(item: dict) -> PullRequest:
    return PullRequest(number=int(item["number"]), title=str(item["title"]), merged=_day(item["merged_at"]))


def _day(timestamp: str) -> date:
    return datetime.fromisoformat(timestamp).date()
