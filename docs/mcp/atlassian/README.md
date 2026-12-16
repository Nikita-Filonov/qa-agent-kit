# 🔌 Atlassian MCP

[Atlassian Rovo MCP](https://support.atlassian.com/atlassian-ai-gateway/docs/get-start-with-the-atlassian-remote-mcp-server/) connects Jira
and Confluence context to your agent.

---

## 🚀 Connection

```bash
uv run qa-agent-kit mcp install atlassian --project ../python-tests
```

---

## ⚙️ Setup

Connects to `https://mcp.atlassian.com/v2/mcp`. Complete OAuth login in your client after
installation. Available actions depend on the Atlassian account and workspace permissions.
