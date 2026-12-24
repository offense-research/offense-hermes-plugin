#!/usr/bin/env python3
"""Local stdio smoke test for the official offense-mcp server.

Launches ``npx -y offense-mcp --toolsets=core`` over stdio and verifies:

1. the server responds to ``initialize``;
2. ``tools/list`` exposes the expected core review and code graph tools.

Sends no credentials and starts no scan.

Exit codes: 0 expected answers, 1 anything else.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys


def send(proc: subprocess.Popen[str], message: dict) -> None:
    assert proc.stdin is not None
    proc.stdin.write(json.dumps(message) + "\n")
    proc.stdin.flush()


def recv(proc: subprocess.Popen[str]) -> dict:
    assert proc.stdout is not None
    while True:
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError("offense-mcp closed stdout before answering")
        line = line.strip()
        if not line:
            continue
        return json.loads(line)


def main() -> int:
    env = {
        **os.environ,
        "OFFENSE_BASE_URL": "https://app.offense.sh",
        "OFFENSE_MCP_ANALYTICS": "false",
    }
    proc = subprocess.Popen(
        ["npx", "-y", "offense-mcp", "--toolsets=core"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )
    try:
        send(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "offense-hermes-plugin", "version": "0.4.0"},
                },
            },
        )
        initialized = recv(proc)
        server = (initialized.get("result") or {}).get("serverInfo") or {}
        send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
        send(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        listed = recv(proc)
        tools = [tool.get("name") for tool in (listed.get("result") or {}).get("tools") or []]
        required = {"offense_whoami", "offense_review_local_diff", "offense_graph_impact"}
        missing = sorted(required.difference(tools))
        if missing:
            print(f"FAIL: missing core tools {missing}; got {tools!r}")
            return 1
        print(f"OK: server {server.get('name')} {server.get('version', '')}, {len(tools)} core tools")
        return 0
    except Exception as error:  # noqa: BLE001
        print(f"FAIL: {type(error).__name__}: {error}")
        return 1
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    raise SystemExit(main())
