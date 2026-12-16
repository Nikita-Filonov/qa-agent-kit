# 🔌 MCP

Connect **Codex**, **Cursor** or **Claude Code** to individual MCP servers.
Run from the kit directory after `uv sync`.

---

## 🚀 Connect your agent

```bash
uv run qa-agent-kit mcp install playwright --agent codex --project ../python-tests
uv run qa-agent-kit mcp install playwright --agent cursor --project ../python-tests
uv run qa-agent-kit mcp install playwright --agent claude-code --project ../python-tests
```

| Agent       | Project configuration |
|-------------|-----------------------|
| Codex       | `.codex/config.toml`  |
| Cursor      | `.cursor/mcp.json`    |
| Claude Code | `.mcp.json`           |

The installer converts the YAML definition to the client's format. Enable the connection in
your client and complete any required login. Check the server's setup before connecting.

---

## 🛠 Servers

| Server                                    | Purpose                                | Setup                                                    |
|-------------------------------------------|----------------------------------------|----------------------------------------------------------|
| [playwright](./playwright.yaml)           | Browser automation                     | [Playwright](../docs/mcp/playwright/README.md)           |
| [chrome-devtools](./chrome-devtools.yaml) | Browser debugging and performance      | [Chrome DevTools](../docs/mcp/chrome-devtools/README.md) |
| [allure](./allure.yaml)                   | Allure Report guidance                 | [Allure Report](../docs/mcp/allure/README.md)            |
| [context7](./context7.yaml)               | Library documentation                  | [Context7](../docs/mcp/context7/README.md)               |
| [github](./github.yaml)                   | GitHub repository context              | [GitHub](../docs/mcp/github/README.md)                   |
| [gitlab](./gitlab.yaml)                   | GitLab projects, merge requests and CI | [GitLab](../docs/mcp/gitlab/README.md)                   |
| [atlassian](./atlassian.yaml)             | Jira and Confluence                    | [Atlassian](../docs/mcp/atlassian/README.md)             |
| [allure-testops](./allure-testops.yaml)   | Your instance's test cases and results | [Allure TestOps](../docs/mcp/allure-testops/README.md)   |

Use `mcp list` to see available servers and `--dry-run` to preview installation.
See [configuration reference](../docs/mcp/README.md) for YAML fields, authentication and merge behavior.
