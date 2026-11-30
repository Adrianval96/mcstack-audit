from datetime import date

from mcstack_audit.application import audit_prs
from mcstack_audit.domain import ChangedFile, PullRequest
from mcstack_audit.html_report import render


class InMemoryPullRequests:
    def __init__(self, prs: list[PullRequest]) -> None:
        self.prs = prs

    def merged_since(self, repo: str, since: date) -> list[PullRequest]:
        return [pr for pr in self.prs if pr.merged >= since]


def pr(number=1, title="[Add] Thing (B5)", merged=date(2026, 11, 18), files=(ChangedFile("src/a.ts", 10),)):
    return PullRequest(number=number, title=title, merged=merged, files=tuple(files))


def run(*prs: PullRequest):
    report = audit_prs(InMemoryPullRequests(list(prs)), "o/r", date(2026, 11, 12))
    return report, [{name: r.status.value for name, r in row.results.items()} for row in report.rows]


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
    report, _ = run(pr(number=2, title="no id"), pr(number=1), pr(number=9, merged=date(2026, 11, 2)))
    assert [row.pr.number for row in report.rows] == [1, 2]
    assert report.totals["Task ID"] == {"pass": 1, "fail": 1}


def test_html_report_lists_rows_and_totals_escaped():
    report, _ = run(pr(number=42, title="[Add] <b>bold</b> (B5)"))
    html = render(report)
    assert "#42" in html and "&lt;b&gt;bold&lt;/b&gt;" in html
    assert "Task ID: 1 pass, 0 warn, 0 fail, 0 n/a" in html
    assert "Size: 1 pass, 0 warn, 0 fail, 0 n/a" in html
