# 🔌 GitLab MCP

The [official GitLab MCP server](https://docs.gitlab.com/user/model_context_protocol/mcp_server/)
provides project, issue, merge request and CI context.

---

## 🚀 Connection

```bash
uv run qa-agent-kit mcp install gitlab \
  --url https://gitlab.com/api/v4/mcp --project ../python-tests
```

For self-managed GitLab, replace the hostname with your instance and keep the `/api/v4/mcp` path.

---

## ⚙️ Setup

MCP access must be enabled for your top-level group on GitLab.com or for your self-managed
instance. Availability depends on the installed GitLab version and administrator settings.

Complete OAuth login in your client after installation. Available tools follow your account permissions.
