from datetime import date

from mcstack_audit.application import audit_prs
from mcstack_audit.domain import BODY_SECTIONS, REQUIRED_SECTIONS, ChangedFile, PullRequest
from mcstack_audit.html_report import render

RULES_SINCE = date(2026, 11, 16)
FULL_BODY = "\n\n".join(f"## {s}\ntext" for s in ("Stack", *BODY_SECTIONS))


class InMemoryPullRequests:
    def __init__(self, prs: list[PullRequest]) -> None:
        self.prs = prs

    def merged_since(self, repo: str, since: date) -> list[PullRequest]:
        return [pr for pr in self.prs if pr.merged >= since]


def pr(number=1, title="[Add] Thing (B5)", body=FULL_BODY, created=date(2026, 11, 17), files=None):
    files = files if files is not None else (ChangedFile("src/a.ts", 10),)
    return PullRequest(number, title, body, created, date(2026, 11, 18), tuple(files))


def run(*prs: PullRequest):
    report = audit_prs(InMemoryPullRequests(list(prs)), "o/r", date(2026, 11, 12), RULES_SINCE)
    return report, [{name: r.status.value for name, r in row.results.items()} for row in report.rows]


def test_full_body_passes_and_only_four_sections_are_required():
    required_only = "\n".join(f"## {s}\ntext" for s in REQUIRED_SECTIONS)
    _, rows = run(pr(body=FULL_BODY), pr(body=FULL_BODY.replace("## Stack", "")), pr(body=required_only))
    assert [r["Body sections"] for r in rows] == ["pass", "pass", "pass"]


def test_missing_sections_fail_and_are_listed():
    report, rows = run(pr(body="## Why\nx\n## What changed\ny"))
    assert rows[0]["Body sections"] == "fail"
    assert report.rows[0].results["Body sections"].detail == "missing: Definition of done, How to review"


def test_sections_out_of_order_fail():
    body = FULL_BODY.replace("## Why", "## Swap").replace("## Left out", "## Why").replace("## Swap", "## Left out")
    report, rows = run(pr(body=body))
    assert rows[0]["Body sections"] == "fail"
    assert report.rows[0].results["Body sections"].detail == "out of order"


def test_optional_section_out_of_place_fails():
    body = "## Why\nx\n## Left out\nnone\n## What changed\nx\n## Definition of done\nx\n## How to review\nx"
    report, _ = run(pr(body=body))
    assert report.rows[0].results["Body sections"].detail == "out of order"


def test_body_check_is_not_applicable_before_rules_date():
    _, rows = run(pr(body="", created=date(2026, 11, 15)))
    assert rows[0]["Body sections"] == "n/a"


def test_task_id_suffixes():
    titles = ["[Add] A (SHOP-09k-b)", "[Add] B (B5)", "[Fix] C (#123)", "[Add] D (SHOP-09k-b, 2/3)",
              "[Chore] E", "[Fix] F (#123) later", "[Add] G ()"]
    _, rows = run(*(pr(number=i, title=t) for i, t in enumerate(titles)))
    assert [r["Task ID"] for r in rows] == ["pass"] * 4 + ["fail"] * 3


def test_size_counts_only_reviewed_lines():
    excluded = [ChangedFile(p, 900) for p in (
        "pnpm-lock.yaml", "apps/web/package-lock.json", "yarn.lock", "uv.lock",
        "src/migrations/2026_add.ts", "src/payload-types.ts", "src/app/(payload)/admin/importMap.js")]
    report, rows = run(
        pr(number=1, files=excluded),
        pr(number=2, files=[*excluded, ChangedFile("src/a.ts", 200)]),
        pr(number=3, files=[ChangedFile("src/a.ts", 151), ChangedFile("tests/a.test.ts", 50)]),
        pr(number=4, files=[ChangedFile("src/a.ts", 300)]),
        pr(number=5, files=[ChangedFile("src/a.ts", 301)]),
    )
    assert [r["Size"] for r in rows] == ["pass", "pass", "warn", "warn", "fail"]
    assert [row.added for row in report.rows] == [0, 200, 201, 300, 301]


def test_totals_and_merge_window():
    old = PullRequest(9, "old", "", date(2026, 11, 1), date(2026, 11, 2), ())
    report, _ = run(pr(number=1), pr(number=2, title="no id", created=date(2026, 11, 13)), old)
    assert [row.pr.number for row in report.rows] == [1, 2]
    assert report.totals["Task ID"] == {"pass": 1, "fail": 1}
    assert report.totals["Body sections"] == {"pass": 1, "n/a": 1}


def test_html_report_lists_rows_and_totals_escaped():
    report, _ = run(pr(number=42, title="[Add] <b>bold</b> (B5)"))
    html = render(report)
    assert "#42" in html and "&lt;b&gt;bold&lt;/b&gt;" in html
    assert "Body sections: 1 pass, 0 warn, 0 fail, 0 n/a" in html
    assert "Task ID: 1 pass, 0 warn, 0 fail, 0 n/a" in html
    assert "Size: 1 pass, 0 warn, 0 fail, 0 n/a" in html
