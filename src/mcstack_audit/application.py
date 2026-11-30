from collections import Counter
from dataclasses import dataclass
from datetime import date
from typing import Protocol

from mcstack_audit.domain import CheckResult, PullRequest, counted_additions, size, task_id


class PullRequestSource(Protocol):
    def merged_since(self, repo: str, since: date) -> list[PullRequest]: ...


@dataclass(frozen=True)
class PullRequestAudit:
    pr: PullRequest
    added: int
    results: dict[str, CheckResult]


@dataclass(frozen=True)
class AuditReport:
    repo: str
    since: date
    rows: list[PullRequestAudit]
    totals: dict[str, Counter[str]]


def audit_prs(source: PullRequestSource, repo: str, since: date) -> AuditReport:
    checks = {
        "Task ID": task_id,
        "Size": size,
    }
    rows = [
        PullRequestAudit(pr, counted_additions(pr), {name: check(pr) for name, check in checks.items()})
        for pr in sorted(source.merged_since(repo, since), key=lambda p: (p.merged, p.number))
    ]
    totals = {name: Counter(row.results[name].status.value for row in rows) for name in checks}
    return AuditReport(repo, since, rows, totals)
