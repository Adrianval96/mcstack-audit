# mcstack-audit

Checks merged PRs against the mcstack rules and writes a single-file HTML report.

## Install

```bash
uv tool install git+https://github.com/Adrianval96/mcstack-audit
```

## Run

It needs `GITHUB_TOKEN` set to a token that can read the repo's pull requests.

```bash
GITHUB_TOKEN=... audit prs --repo OWNER/NAME --since 2026-11-12 --out report.html
```

`--since` takes PRs merged on or after that date (UTC).

Each PR is checked against mcstack `rules/pull-requests.md`:

- **Task ID:** the title ends with the task in parentheses, e.g. `(SHOP-09k-b)`, `(#123)` or `(SHOP-09k-b, 2/3)`.
- **Size:** pass at 200 added lines or fewer, warn at 201 to 300 (How to review must say why it can't be thinner), fail over 300 (allowed only for a step that can't be split thinner). Migrations, lockfiles (`pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`, `uv.lock`) and generated files (`src/payload-types.ts`, `importMap.js`) aren't counted.

The report holds PR titles and dates. Don't commit it.

## Develop

```bash
uv run pytest
```
