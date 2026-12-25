# 🔌 MCP

Connect your coding agent to browser tools, documentation and project services.

---

## 🚀 Connection

```bash
qa-agent-kit mcp list
qa-agent-kit mcp install playwright
```

Choose a server below for its requirements and authentication setup.

---

## 🛠 Servers

| Server                                         | Purpose                                |
| ---------------------------------------------- | -------------------------------------- |
| [Playwright](./playwright/README.md)           | Browser automation                     |
| [Chrome DevTools](./chrome-devtools/README.md) | Browser debugging and performance      |
| [Allure Report](./allure/README.md)            | Allure Report integration guidance     |
| [Context7](./context7/README.md)               | Library documentation                  |
| [GitHub](./github/README.md)                   | Repositories, issues and pull requests |
| [GitLab](./gitlab/README.md)                   | Projects, merge requests and CI        |
| [Atlassian](./atlassian/README.md)             | Jira and Confluence                    |
| [Allure TestOps](./allure-testops/README.md)   | Test cases and execution results       |

---

## 🔌 Clients

Codex is the default. Select another client with `--agent`:

```bash
qa-agent-kit mcp install playwright --agent cursor
```

| Agent                                                                              | `--agent`     | Project configuration     |
| ---------------------------------------------------------------------------------- | ------------- | ------------------------- |
| Codex                                                                              | `codex`       | `.codex/config.toml`      |
| Cursor                                                                             | `cursor`      | `.cursor/mcp.json`        |
| Claude Code                                                                        | `claude-code` | `.mcp.json`               |
| [GigaCode CLI](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/mcp) | `gigacode`    | `.gigacode/settings.json` |
| [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/mcp/)        | `qwen-code`   | `.qwen/settings.json`     |

The installer writes the connection in the client's format. Enable it in your agent and complete
any required login. Environment variables used for authentication must be available to the agent process.
Token values are not copied into configuration files.

For an instance such as [GitLab](./gitlab/README.md), pass the full endpoint with
`--url`. Keep credentials out of the URL. After installation, verify the connection
in your client.

The installer rejects credential parameters such as `private_token` in endpoints.
If rewriting a JSON setting would lose numeric precision, the installer leaves
the file untouched and reports the conflict.
