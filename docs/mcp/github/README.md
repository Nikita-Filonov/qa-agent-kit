# 🔌 GitHub MCP

[GitHub MCP](https://github.com/github/github-mcp-server) provides repository and pull request
context. The kit uses GitHub's remote read-only endpoint.

---

## 🚀 Connection

```bash
uv run qa-agent-kit mcp install github --project ../python-tests
```

---

## ⚙️ Setup

Set `GITHUB_PERSONAL_ACCESS_TOKEN` in the agent's environment with access to the repositories
you need. The connection uses `https://api.githubcopilot.com/mcp/readonly`.
