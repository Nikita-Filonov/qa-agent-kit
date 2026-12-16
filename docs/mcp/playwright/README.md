# 🔌 Playwright MCP

Browser automation using [Microsoft Playwright MCP](https://github.com/microsoft/playwright-mcp).

---

## 🚀 Connection

```bash
uv run qa-agent-kit mcp install playwright --project ../python-tests
```

---

## ⚙️ Setup

Requires Node.js 20+ and a supported browser. If Chrome is unavailable, use the server's
`browser_install` tool or install a supported browser following the upstream instructions.
The [server configuration](../../../mcp/playwright.yaml) uses headless mode with an isolated browser profile.
