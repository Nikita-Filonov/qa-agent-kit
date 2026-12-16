# 🔌 Allure TestOps MCP

[Allure TestOps MCP](https://docs.qameta.io/reference/ecosystem/mcp-server/) provides tools
for test cases and execution results in your TestOps instance.

---

## 🚀 Connection

```bash
uv run qa-agent-kit mcp install allure-testops \
  --url https://testops.example.com/api/mcp --project ../python-tests
```

---

## ⚙️ Setup

Replace the example URL with your instance's MCP endpoint. Set `TESTOPS_AUTHORIZATION` in
the agent environment to the complete authorization value: `api-token <your-token>`.
The kit references that variable as the `Authorization` header without adding `Bearer`.

Codex enables `testops_find_testcases`, `testops_find_testresults` and `testops_get_project`.
Claude Code and Cursor do not receive that tool filter; use appropriate account permissions
and client tool settings. Availability depends on your TestOps version and instance setup.
