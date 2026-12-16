# 🔌 Allure Report MCP

The [Allure Report MCP server](https://allurereport.org/docs/mcp/) supplies guidance for
Allure Report integration and reporting.

---

## 🚀 Connection

```bash
uv run qa-agent-kit mcp install allure --project ../python-tests
```

---

## ⚙️ Setup

Connects to `https://allurereport.org/mcp`. No token is configured by the kit.
For test cases and execution results stored in an instance, use
[Allure TestOps](../allure-testops/README.md).
