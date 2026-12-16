# 🔌 MCP

Connect servers to **Codex**, **Cursor** or **Claude Code** from one YAML catalog.
Run these commands from the kit directory after `uv sync`.

---

## 🚀 Connect your agent

```bash
# Codex
uv run qa-agent-kit mcp install playwright --agent codex --project ../my-tests

# Cursor
uv run qa-agent-kit mcp install playwright --agent cursor --project ../my-tests

# Claude Code
uv run qa-agent-kit mcp install playwright --agent claude-code --project ../my-tests
```

| Agent | Project configuration |
| --- | --- |
| Codex | `.codex/config.toml` |
| Cursor | `.cursor/mcp.json` |
| Claude Code | `.mcp.json` |

The installer converts YAML definitions into the client's format and preserves other settings
and servers. Enable the connection in your client and complete any required authentication.
Playwright needs Node.js and a browser; see [setup](../docs/mcp/playwright/README.md).

---

## 📦 Servers and presets

```bash
uv run qa-agent-kit mcp list
uv run qa-agent-kit mcp install --preset ui --agent cursor --project ../my-tests
```

- [servers](./servers) — individual connections, including browser tools and remote services.
- [presets](./presets) — named sets of servers: `ui`, `api` and `team`.

Use `--dry-run` to preview changes. See [MCP documentation](../docs/mcp/README.md) for server
requirements, environment variables and adding your own definitions.
