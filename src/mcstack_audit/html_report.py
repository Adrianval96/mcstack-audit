from html import escape

from mcstack_audit.application import AuditReport

STYLE = """body{font:14px system-ui,sans-serif;margin:24px;color:#222}
table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:4px 8px;text-align:left;vertical-align:top}
.pass{background:#e3f5e1}.warn{background:#fdf3d0}.fail{background:#fbe3e3}.na{color:#888}small{display:block;color:#555}"""


def render(report: AuditReport) -> str:
    totals = "".join(
        f"<li>{name}: {t['pass']} pass, {t['warn']} warn, {t['fail']} fail, {t['n/a']} n/a</li>" for name, t in report.totals.items()
    )
    rows = "".join(
        f"<tr><td>#{row.pr.number}</td><td>{escape(row.pr.title)}</td>"
        f"<td>{row.pr.merged.isoformat()}</td><td>{row.added}</td>"
        + "".join(
            f'<td class="{r.status.value.replace("/", "")}">{r.status.value}<small>{escape(r.detail)}</small></td>'
            for r in row.results.values()
        )
        + "</tr>"
        for row in report.rows
    )
    header = "".join(f"<th>{name}</th>" for name in ("PR", "Title", "Merged", "Added", *report.totals))
    title = f"mcstack PR audit: {escape(report.repo)} since {report.since.isoformat()}"
    return (
        f'<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>'
        f"<style>{STYLE}</style></head><body><h1>{title}</h1>"
        f"<p>{len(report.rows)} merged PRs</p><ul>{totals}</ul>"
        f"<table><tr>{header}</tr>{rows}</table></body></html>"
    )
