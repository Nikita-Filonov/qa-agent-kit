# 🔌 Chrome DevTools MCP

[Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) provides browser
inspection, debugging and performance tools.

---

## 🚀 Connection

```bash
uv run qa-agent-kit mcp install chrome-devtools --project ../python-tests
```

---

## ⚙️ Setup

Requires Node.js 22.12+ LTS and a supported Chrome installation.
The [server configuration](../../../mcp/chrome-devtools.yaml) uses headless mode with usage
statistics and performance CrUX requests disabled.
