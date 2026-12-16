# 🔌 MCP

A shared YAML catalog supplies connections for **Codex**, **Cursor** and **Claude Code**.
The installer writes the client's native configuration; the client runs or connects to the server.

---

## 📑 Table of Contents

- [Connect your agent](#-connect-your-agent)
- [Servers](#-servers)
- [Presets](#-presets)
- [Configuration](#-configuration)
- [Add a server or preset](#-add-a-server-or-preset)

---

## 🚀 Connect your agent

```bash
uv run qa-agent-kit mcp install playwright --agent codex --project ../my-tests
uv run qa-agent-kit mcp install playwright --agent cursor --project ../my-tests
uv run qa-agent-kit mcp install playwright --agent claude-code --project ../my-tests
```

| Agent       | File                 | Format |
|-------------|----------------------|--------|
| Codex       | `.codex/config.toml` | TOML   |
| Cursor      | `.cursor/mcp.json`   | JSON   |
| Claude Code | `.mcp.json`          | JSON   |

Enable or trust the project connection in your client. Complete login for services using OAuth.
Local Node.js servers require Node.js and use `npx` to download the pinned package on first use.
Check each server's setup below for additional requirements.

---

## 🛠 Servers

| Name              | Purpose                                | Setup                                          |
|-------------------|----------------------------------------|------------------------------------------------|
| `playwright`      | Browser automation                     | [Playwright](./playwright/README.md)           |
| `chrome-devtools` | Browser debugging and performance      | [Chrome DevTools](./chrome-devtools/README.md) |
| `allure`          | Allure Report guidance                 | [Allure Report](./allure/README.md)            |
| `context7`        | Library documentation                  | [Context7](./context7/README.md)               |
| `github`          | GitHub repository context              | [GitHub](./github/README.md)                   |
| `atlassian`       | Jira and Confluence                    | [Atlassian](./atlassian/README.md)             |
| `allure-testops`  | Your instance's test cases and results | [Allure TestOps](./allure-testops/README.md)   |

---

## 📦 Presets

| Preset | Servers             |
|--------|---------------------|
| `ui`   | Playwright + Allure |
| `api`  | Context7 + Allure   |
| `team` | GitHub + Atlassian  |

```bash
uv run qa-agent-kit mcp list
uv run qa-agent-kit mcp install --preset ui --agent cursor --project ../my-tests
```

---

## ⚙️ Configuration

Existing settings and unrelated servers are preserved. Identical connections are skipped;
a same-named connection with different settings causes an error before writing. TOML comments
are retained; JSON is formatted when entries are added. Use `--dry-run` to preview changes.

Credentials remain environment variable references. Set the required variables in the agent's
environment; the installer never copies their values. Remote connections require network access.

---

## ➕ Add a server or preset

Create a file in [mcp/servers](../../mcp/servers):

```yaml
name: project-docs
description: Project documentation
url: https://docs.example.com/mcp
bearer_token_env: PROJECT_DOCS_TOKEN
```

Use `command` and `args` for local processes. Instance-specific connections use `requires_url: true`
and receive their endpoint through `--url`. Use `header_env` to map header names to environment
variables. `enabled_tools` applies a tool filter in Codex; the other adapters omit that field.

Create a file in [mcp/presets](../../mcp/presets) to group existing servers:

```yaml
name: browser-docs
description: Browser tools and library documentation
servers:
  - playwright
  - context7
```

Use `.yaml` files and unique names within each catalog. Definitions are validated before installation.
Client paths and output formats are implemented in [adapters](../../qa_agent_kit/adapters).
