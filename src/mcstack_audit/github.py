import json
import re
import urllib.request
from datetime import date, datetime

from mcstack_audit.domain import ChangedFile, PullRequest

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
                prs.append(self._pull_request(repo, item))
        return prs

    def _pull_request(self, repo: str, item: dict) -> PullRequest:
        files_url = f"{API}/repos/{repo}/pulls/{item['number']}/files?per_page=100"
        return PullRequest(
            number=int(item["number"]),
            title=str(item["title"]),
            body=str(item["body"] or ""),
            created=_day(item["created_at"]),
            merged=_day(item["merged_at"]),
            files=tuple(ChangedFile(str(f["filename"]), int(f["additions"])) for f in self._pages(files_url)),
        )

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


def _day(timestamp: str) -> date:
    return datetime.fromisoformat(timestamp).date()
