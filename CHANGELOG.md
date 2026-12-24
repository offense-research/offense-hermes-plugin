# Changelog

## 0.4.0

- Migrated from the retired hosted `https://app.purpleteam.sh/mcp` prepaid
  endpoint to the official local stdio MCP server
  (`npx -y offense-mcp --toolsets=core`) pointing at `https://app.offense.sh`.
- Disabled MCP telemetry by default (`OFFENSE_MCP_ANALYTICS=false`) and removed
  obsolete `offense.topup` / `offense.security_call` prepaid catalog metadata.
- Updated `plugin.json`, `mcp.json`, `README.md`, `skills/offense/SKILL.md`,
  `scripts/smoke_mcp.py`, and `tests/test_package.py` to match the current
  Offense product (`offense.sh`).

## 0.3.0

- Replaced the legacy native Python tools with a portable Hermes package.
- Added `plugin.json`, `mcp.json`, and bundled `skills/offense/SKILL.md`.

## 0.2.1

- Sent an explicit `User-Agent` header on live contract checks.

## 0.2.0

- Moved credentials to Hermes' secret route (`OFFENSE_API_KEY`).

## 0.1.0

- First release for Hermes.
