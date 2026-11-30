import re
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

BODY_SECTIONS = (
    "Why",
    "What changed",
    "Definition of done",
    "How to review",
    "How to test",
    "Tests",
    "Not verified",
    "Left out",
)
REQUIRED_SECTIONS = BODY_SECTIONS[:4]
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
    NOT_APPLICABLE = "n/a"


@dataclass(frozen=True)
class ChangedFile:
    path: str
    additions: int


@dataclass(frozen=True)
class PullRequest:
    number: int
    title: str
    body: str
    created: date
    merged: date
    files: tuple[ChangedFile, ...]


@dataclass(frozen=True)
class CheckResult:
    status: Status
    detail: str = ""


def body_sections(pr: PullRequest, rules_since: date) -> CheckResult:
    if pr.created < rules_since:
        return CheckResult(Status.NOT_APPLICABLE)
    found = [m.strip().lower() for m in re.findall(r"^##[ \t]+(.+)$", pr.body, re.MULTILINE)]
    missing = [s for s in REQUIRED_SECTIONS if s.lower() not in found]
    if missing:
        return CheckResult(Status.FAIL, "missing: " + ", ".join(missing))
    known = [s.lower() for s in BODY_SECTIONS]
    order = [h for h in found if h in known]
    if order != sorted(set(order), key=known.index):
        return CheckResult(Status.FAIL, "out of order")
    return CheckResult(Status.PASS)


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
