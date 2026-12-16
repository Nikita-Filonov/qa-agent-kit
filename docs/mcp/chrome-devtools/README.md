# 🔌 Chrome DevTools MCP

[Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) provides browser
inspection, debugging and performance tools. The kit pins `chrome-devtools-mcp@1.16.0` and
uses headless mode with usage statistics and performance CrUX requests disabled.

---

## 🚀 Connection

```bash
uv run qa-agent-kit mcp install chrome-devtools --project ../python-tests
```

---

## ⚙️ Setup

Use Node.js 22.12+ LTS and a supported Chrome installation. Choose this server when the task
needs DevTools diagnostics; Playwright is the default browser automation option.
