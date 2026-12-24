# Offense for Hermes

Official [Offense](https://offense.sh) security plugin for Hermes. Connects
Hermes to the local [`offense-mcp`](https://github.com/offense-research/offense-mcp)
stdio MCP server (`npx -y offense-mcp --toolsets=core`) for:

- **Local git diff and file security reviews** (auth/IDOR, Postgres/Supabase RLS,
  secrets, GitHub Actions/IaC, and AI tool files)
- **Zero-model local code graph** (callers, blast radius, HTTP routes, affected tests)
- **Dependency reachability and IaC context checks**
- **GitHub App repository and PR scan inspection** via `https://app.offense.sh`

Offense also runs continuous out-of-band security sweeps across GitHub and
Cloudflare, answers teams via a read-only `@Offense` Slack teammate, verifies PR
vulnerabilities with a 3-pass adversarial scanner (`Fix Verified` re-checks), and
publishes a live 60-day AI-verifiable trust badge. Free open-core CLI/MCP and
public PR demo, $20/mo Solo, $200/mo flat Founding Team.

- Portable Hermes package (`plugin.json` + `mcp.json` + bundled skill)
- Runs `offense-mcp` locally over stdio with telemetry disabled (`OFFENSE_MCP_ANALYTICS=false`)
- API key passes through Hermes' secret route (`OFFENSE_API_KEY`), never stored in the plugin
- Server marked `trust: untrusted` so Hermes confirms before write-capable tool calls

## Install

From the Hermes plugin catalog:

```sh
hermes plugins install offense
```

Or directly from GitHub:

```sh
hermes plugins install offense-research/offense-hermes-plugin --enable
```

Restart Hermes (or start a new session), then ask *"what Offense tools do you have?"* or run `/offense`.

## Configure

Local code graph and CLI/MCP setup work with Node.js (`npx`). To connect hosted
GitHub App scans on `https://app.offense.sh`:

1. Either sign in via device flow (`offense_login_start` -> `offense_login_finish`), or
2. Create an API key at <https://app.offense.sh> and set `OFFENSE_API_KEY` in
   Hermes -> **Settings -> Plugins -> Offense** (masked field).

Documentation: <https://offense.sh/mcp>

## Verify

Run the package tests:

```sh
pytest tests
```

Run the local stdio MCP smoke test (requires Node.js / `npx`):

```sh
python scripts/smoke_mcp.py
```

## License

Apache-2.0. See [LICENSE](LICENSE).
