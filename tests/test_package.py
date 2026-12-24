"""Validate the portable package against the Hermes Agent Plugins contract."""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
MCP_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"
SKIP_PARTS = {".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".venv"}


def package_files():
    for path in ROOT.rglob("*"):
        if path.is_file() and not SKIP_PARTS.intersection(path.parts):
            yield path


def load_json(name: str) -> dict:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def test_plugin_manifest_is_portable():
    manifest = load_json("plugin.json")
    assert manifest["$schema"] == PLUGIN_SCHEMA
    assert manifest["name"] == "offense"
    assert re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"])
    assert manifest["license"] == "Apache-2.0"
    assert manifest["homepage"] == "https://offense.sh"
    assert manifest["repository"] == "https://github.com/offense-research/offense-hermes-plugin"
    assert "security" in manifest["keywords"]


def test_no_native_plugin_left_behind():
    """A package is either portable (plugin.json) or native (plugin.yaml), not both."""
    assert not (ROOT / "plugin.yaml").exists()
    assert not (ROOT / "__init__.py").exists()


def test_api_key_uses_hermes_secret_route():
    extension = load_json("plugin.json")["extensions"]["com.nousresearch.hermes"]
    schema = extension["config_schema"]["api_key"]
    assert schema["type"] == "secret"
    assert schema["env"] == "OFFENSE_API_KEY"
    assert "app.offense.sh" in schema["description"]


def test_mcp_server_policy():
    extension = load_json("plugin.json")["extensions"]["com.nousresearch.hermes"]
    server = extension["servers"]["offense"]
    assert server["trust"] == "untrusted"


def test_mcp_json_shape_and_stdio_config():
    config = load_json("mcp.json")
    assert set(config) == {"$schema", "mcpServers"}
    assert config["$schema"] == MCP_SCHEMA
    server = config["mcpServers"]["offense"]
    assert server["type"] == "stdio"
    assert server["command"] == "npx"
    assert server["args"] == ["-y", "offense-mcp", "--toolsets=core"]
    assert server["env"]["OFFENSE_BASE_URL"] == "https://app.offense.sh"
    assert server["env"]["OFFENSE_API_KEY"] == "${OFFENSE_API_KEY}"
    assert server["env"]["OFFENSE_MCP_ANALYTICS"] == "false"


def test_skill_frontmatter_and_content():
    skill_path = ROOT / "skills" / "offense" / "SKILL.md"
    text = skill_path.read_text(encoding="utf-8")
    assert text.startswith("---\n")
    frontmatter = yaml.safe_load(text.split("---", 2)[1])
    assert frontmatter["name"] == "offense"
    assert frontmatter["license"] == "Apache-2.0"
    assert frontmatter["description"]
    # Agent Skills v1: metadata must be a flat string map (nested maps are rejected).
    assert all(isinstance(value, str) for value in frontmatter["metadata"].values())
    for tool in ("offense_whoami", "offense_review_local_diff", "offense_graph_impact"):
        assert tool in text


def test_no_legacy_purpleteam_or_topup_references():
    for rel in ("plugin.json", "mcp.json", "README.md", "skills/offense/SKILL.md", "scripts/smoke_mcp.py"):
        content = (ROOT / rel).read_text(encoding="utf-8")
        assert "purpleteam.sh" not in content, f"legacy domain in {rel}"
        assert "offense.topup" not in content, f"legacy topup tool in {rel}"


def test_no_credentials_or_self_updater_in_package():
    banned_names = {"update.mjs", "update.js"}
    secret_re = re.compile(r"offense_sk_[0-9a-fA-F]{16,}")
    for path in package_files():
        if path.name == "LICENSE":
            continue
        assert path.name not in banned_names, f"self-updater must not ship: {path}"
        if path.suffix in {".py", ".json", ".md", ".yaml", ".yml", ".mjs", ".js"}:
            content = path.read_text(encoding="utf-8", errors="replace")
            assert not secret_re.search(content), f"looks like a literal API key: {path}"


def test_no_compiled_payloads():
    banned_suffixes = {".so", ".dll", ".dylib", ".exe", ".node", ".wasm", ".pyc", ".pyo"}
    for path in package_files():
        assert path.suffix not in banned_suffixes, f"unscannable payload: {path}"


def test_readme_documents_offense_sh_and_api_key():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "OFFENSE_API_KEY" in readme
    assert "https://offense.sh" in readme
    assert "offense-mcp" in readme
