---
name: offense
description: >-
  Run local git diff security checks, zero-model code graph impact analysis,
  dependency/IaC audits, and GitHub PR security scans through the official
  Offense MCP server (offense-mcp) at https://offense.sh.
license: Apache-2.0
metadata:
  author: Offense Research
  version: "0.4.0"
  category: security
  tags: security, appsec, code-review, dependencies, mcp, offense
---

# Offense

Offense supplies verified security evidence for coding agents and engineering
teams. This plugin connects Hermes to the official local
[Offense MCP server](https://github.com/offense-research/offense-mcp)
(`npx -y offense-mcp --toolsets=core`), exposing the lean `core` toolset as
`mcp__offense__<tool>`.

## Safety rules

- Inspect only repositories and branches the user owns or is authorized to audit.
- Audit-only requests do not authorize code edits, PR publication, or repository
  configuration changes.
- Never ask for or print API keys, connector tokens, or credentials. Set
  `OFFENSE_API_KEY` through Hermes' secret store (`Settings -> Plugins -> Offense`)
  or authenticate via device flow (`offense_login_start` / `offense_login_finish`).
- Partial, failed, or queued checks are not clean passes. Report coverage gaps
  and verify fixes before declaring an issue resolved.
- Redact any secrets found in diffs or logs before quoting excerpts into chat.

## Core tools (`--toolsets=core`)

| Server tool | Use |
| --- | --- |
| `offense_whoami` | Check current Offense authentication and workspace. |
| `offense_login_start` / `offense_login_finish` | Browser-approved device sign-in for `app.offense.sh`. |
| `offense_review_local_diff` | Pre-push security review of your local git diff (auth/IDOR, Postgres/Supabase RLS, secrets, CI, AI tool files). |
| `offense_review_files` | Targeted security review of specific repository files. |
| `offense_graph_status` / `offense_graph_callers` / `offense_graph_impact` / `offense_graph_routes` / `offense_graph_tests` | Zero-model local code graph: trace callers, blast radius, HTTP routes, and affected tests. |
| `offense_scan_dependencies` | Dependency vulnerability and reachability scan. |
| `offense_analyze_iac_context` | Infrastructure-as-code and GitHub Actions security context. |
| `offense_list_scan_repositories` / `offense_start_repository_scan` / `offense_get_repository_scan` / `offense_wait_for_repository_scan` / `offense_list_repository_scan_findings` / `offense_set_pull_request_scan` | Trigger and inspect GitHub App PR and repository security scans on `app.offense.sh`. |

## Typical workflow

1. For local pre-push checks, run `offense_review_local_diff` and inspect blast
   radius with `offense_graph_impact` or `offense_graph_callers`.
2. For dependency or workflow changes, run `offense_scan_dependencies` and
   `offense_analyze_iac_context`.
3. For hosted GitHub App repository scans, check `offense_whoami`, list
   connected repos with `offense_list_scan_repositories`, and inspect findings
   with `offense_list_repository_scan_findings`.

## Setup

- Requires Node.js (`npx`) so Hermes can launch `offense-mcp` locally over stdio.
- For hosted repository scans on `https://app.offense.sh`, either set
  `OFFENSE_API_KEY` in Hermes (`Settings -> Plugins -> Offense`) or call
  `offense_login_start` to sign in via browser.
- Docs: <https://offense.sh/mcp>
