from collections import Counter
from dataclasses import dataclass
from datetime import date
from typing import Protocol

from mcstack_audit.domain import CheckResult, PullRequest, body_sections, counted_additions, size, task_id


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


def audit_prs(source: PullRequestSource, repo: str, since: date, body_rules_since: date) -> AuditReport:
    checks = {
        "Body sections": lambda pr: body_sections(pr, body_rules_since),
        "Task ID": task_id,
        "Size": size,
    }
    rows = [
        PullRequestAudit(pr, counted_additions(pr), {name: check(pr) for name, check in checks.items()})
        for pr in sorted(source.merged_since(repo, since), key=lambda p: (p.merged, p.number))
    ]
    totals = {name: Counter(row.results[name].status.value for row in rows) for name in checks}
    return AuditReport(repo, since, rows, totals)
