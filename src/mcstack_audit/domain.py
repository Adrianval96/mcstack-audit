import re
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

TASK_SUFFIX = re.compile(r"\((#\d+|[A-Za-z0-9][\w.-]*)(, \d+/\d+)?\)\s*$")


class Status(StrEnum):
    PASS = "pass"
    FAIL = "fail"


@dataclass(frozen=True)
class PullRequest:
    number: int
    title: str
    merged: date


@dataclass(frozen=True)
class CheckResult:
    status: Status
    detail: str = ""


def task_id(pr: PullRequest) -> CheckResult:
    if TASK_SUFFIX.search(pr.title):
        return CheckResult(Status.PASS)
    return CheckResult(Status.FAIL, "no (TASK) at end of title")
