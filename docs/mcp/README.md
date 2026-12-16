# 🔌 MCP

Connect your coding agent to browser tools, documentation and project services.

---

## 🚀 Connection

```bash
uv run qa-agent-kit mcp list
uv run qa-agent-kit mcp install playwright --project ../python-tests
```

Choose a server below for its requirements and authentication setup.

---

## 🛠 Servers

| Server | Purpose |
| --- | --- |
| [Playwright](./playwright/README.md) | Browser automation |
| [Chrome DevTools](./chrome-devtools/README.md) | Browser debugging and performance |
| [Allure Report](./allure/README.md) | Allure Report integration guidance |
| [Context7](./context7/README.md) | Library documentation |
| [GitHub](./github/README.md) | Repositories, issues and pull requests |
| [GitLab](./gitlab/README.md) | Projects, merge requests and CI |
| [Atlassian](./atlassian/README.md) | Jira and Confluence |
| [Allure TestOps](./allure-testops/README.md) | Test cases and execution results |

---

## 🔌 Clients

Codex is the default. Select another client with `--agent`:

```bash
uv run qa-agent-kit mcp install playwright --agent cursor --project ../python-tests
```

| Agent                                                                              | `--agent`     | Project configuration     |
|------------------------------------------------------------------------------------|---------------|---------------------------|
| Codex                                                                              | `codex`       | `.codex/config.toml`      |
| Cursor                                                                             | `cursor`      | `.cursor/mcp.json`        |
| Claude Code                                                                        | `claude-code` | `.mcp.json`               |
| [GigaCode CLI](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/mcp) | `gigacode`    | `.gigacode/settings.json` |
| [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/mcp/)        | `qwen-code`   | `.qwen/settings.json`     |

The installer writes the connection in the client's format. Enable it in your agent and complete
any required login. Environment variables used for authentication must be available to the agent process.
Token values are not copied into configuration files.

---

## 📄 Configuration

Each server has a YAML definition in [mcp](../../mcp).

```yaml
name: project-docs
description: Project documentation
url: https://docs.example.com/mcp
bearer_token_env: PROJECT_DOCS_TOKEN
```

| Field                 | Purpose                                           |
|-----------------------|---------------------------------------------------|
| `name`, `description` | Server identifier and description                 |
| `command`, `args`     | Executable and arguments for a local server       |
| `url`                 | Streamable HTTP endpoint for a remote server      |
| `requires_url`        | Require an instance endpoint through `--url`      |
| `bearer_token_env`    | Environment variable containing the bearer token  |
| `header_env`          | Header names mapped to environment variable names |
| `enabled_tools`       | Codex tool filter; omitted for other clients      |

Choose a local command or a remote endpoint. For instance-specific services, set `requires_url: true`
and pass the full MCP endpoint with `--url`. See [GitLab](./gitlab/README.md) for an example.

---

## ➕ Add a server

Add `mcp/<name>.yaml` with a unique name and a setup page under `docs/mcp/<name>/`.
Link the page in the server table above. The CLI discovers new definitions automatically.
