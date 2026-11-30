# mcstack-audit

Checks merged PRs against the mcstack rules and writes a single-file HTML report.

## Install

```bash
uv tool install git+https://github.com/Adrianval96/mcstack-audit
```

## Run

It needs `GITHUB_TOKEN` set to a token that can read the repo's pull requests.

```bash
GITHUB_TOKEN=... audit prs --repo OWNER/NAME --since 2026-11-12 --body-rules-since 2026-11-16 --out report.html
```

- `--since`: PRs merged on or after this date (UTC).
- `--body-rules-since`: PRs created before this date show "n/a" for the body check. Defaults to `--since`.

Each PR is checked against mcstack `rules/pull-requests.md`:

- **Body sections:** `## Why`, `## What changed`, `## Definition of done`, `## How to review`, `## How to test`, `## Tests`, `## Not verified` and `## Left out`, in that order. `## Stack` is optional.
- **Task ID:** the title ends with the task in parentheses, e.g. `(SHOP-09k-b)`, `(#123)` or `(SHOP-09k-b, 2/3)`.
- **Size:** under 200 added lines, not counting migrations, lockfiles (`pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`, `uv.lock`) and generated files (`src/payload-types.ts`, `importMap.js`).

The report holds PR titles and dates. Don't commit it.

## Develop

```bash
uv run pytest
```
