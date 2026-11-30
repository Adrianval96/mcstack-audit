import re
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

SIZE_WARNING = 200
SIZE_CAP = 300
LOCKFILES = {"pnpm-lock.yaml", "package-lock.json", "yarn.lock", "uv.lock"}
GENERATED_PATHS = ("src/payload-types.ts",)
GENERATED_NAMES = {"importMap.js"}
TASK_SUFFIX = re.compile(r"\((#\d+|[A-Za-z0-9][\w.-]*)(, \d+/\d+)?\)\s*$")


class Status(StrEnum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"


@dataclass(frozen=True)
class ChangedFile:
    path: str
    additions: int


@dataclass(frozen=True)
class PullRequest:
    number: int
    title: str
    merged: date
    files: tuple[ChangedFile, ...]


@dataclass(frozen=True)
class CheckResult:
    status: Status
    detail: str = ""


def task_id(pr: PullRequest) -> CheckResult:
    if TASK_SUFFIX.search(pr.title):
        return CheckResult(Status.PASS)
    return CheckResult(Status.FAIL, "no (TASK) at end of title")


def is_counted(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    if "migrations" in path.split("/")[:-1] or name in LOCKFILES or name in GENERATED_NAMES:
        return False
    return not any(path == g or path.endswith("/" + g) for g in GENERATED_PATHS)


def counted_additions(pr: PullRequest) -> int:
    return sum(f.additions for f in pr.files if is_counted(f.path))


def size(pr: PullRequest) -> CheckResult:
    added = counted_additions(pr)
    if added <= SIZE_WARNING:
        return CheckResult(Status.PASS, f"{added} counted lines")
    if added <= SIZE_CAP:
        return CheckResult(Status.WARN, f"{added} counted lines: How to review must say why it can't be thinner")
    return CheckResult(Status.FAIL, f"{added} counted lines: over {SIZE_CAP}, only for a step that can't be split thinner")
