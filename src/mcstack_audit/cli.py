import argparse
from datetime import date


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="audit", description="Check merged PRs against the mcstack rules.")
    commands = parser.add_subparsers(dest="command", required=True)
    prs = commands.add_parser("prs", help="audit PRs merged into a repo")
    prs.add_argument("--repo", required=True, help="OWNER/NAME")
    prs.add_argument("--since", required=True, type=date.fromisoformat, help="YYYY-MM-DD, merged on or after")
    prs.add_argument(
        "--body-rules-since",
        type=date.fromisoformat,
        help="YYYY-MM-DD; PRs created earlier show n/a for body sections (default: --since)",
    )
    prs.add_argument("--out", required=True, help="path of the HTML report to write")
    args = parser.parse_args(argv)
    args.body_rules_since = args.body_rules_since or args.since
    return args
