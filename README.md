# QA Agent Kit

🧪 Skills, MCP configurations and project instructions for QA automation.

[![CI](https://github.com/Nikita-Filonov/qa-agent-kit/actions/workflows/checks.yml/badge.svg)](https://github.com/Nikita-Filonov/qa-agent-kit/actions/workflows/checks.yml)
[![License](https://img.shields.io/github/license/Nikita-Filonov/qa-agent-kit)](./LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/Nikita-Filonov/qa-agent-kit?style=social)](https://github.com/Nikita-Filonov/qa-agent-kit/stargazers)

_Made with ❤️ by [@NikitaFilonov](https://t.me/sound_right)_

---

## 📑 Table of Contents

- ✨ [About](#-about)
- 📦 [Installation](#-installation)
- 🚀 [Quick Start](#-quick-start)
- 📘 [Documentation](#-documentation)

---

## ✨ About

**QA Agent Kit** gives coding agents reusable workflows and project conventions for test automation.
Supports **Codex**, **Cursor** and **Claude Code**, with **Python** and **Go** skills.

- **Skills** — analyze projects, design scenarios, write, review and debug tests.
- **MCP** — connect browser tools, documentation and project context.
- **Project instructions** — combine shared rules with language conventions in `AGENTS.md`.
- **Prompts** — start common testing tasks with concrete inputs.

---

## 📦 Installation

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone https://github.com/Nikita-Filonov/qa-agent-kit.git
cd qa-agent-kit
uv sync
```

---

## 🚀 Quick Start

Run from the kit directory. `--project` points to your existing project.

```bash
# Install shared and Python skills
uv run qa-agent-kit skills install --project ../my-tests

# Connect Playwright MCP
uv run qa-agent-kit mcp install playwright --project ../my-tests

# Create shared and Python project instructions
uv run qa-agent-kit agents init --project ../my-tests
```

### Choose your agent

Codex is the default. Use `--agent` for both skills and MCP:

```bash
uv run qa-agent-kit mcp install playwright --agent codex --project ../my-tests
uv run qa-agent-kit mcp install playwright --agent cursor --project ../my-tests
uv run qa-agent-kit mcp install playwright --agent claude-code --project ../my-tests
```

| Agent       | Skills            | MCP configuration    |
|-------------|-------------------|----------------------|
| Codex       | `.agents/skills/` | `.codex/config.toml` |
| Cursor      | `.cursor/skills/` | `.cursor/mcp.json`   |
| Claude Code | `.claude/skills/` | `.mcp.json`          |

Playwright MCP needs Node.js and a browser; see [server setup](./docs/mcp/playwright/README.md).
For Claude Code, import the generated instructions with `@AGENTS.md` in `CLAUDE.md`.

### Choose your language

Python is the default. For Go:

```bash
uv run qa-agent-kit skills install --language go --project ../go-tests
uv run qa-agent-kit agents init --language go --project ../go-tests
```

Use the parts you need. `--dry-run` previews changes; conflicting existing files are preserved.
Adapt the generated project instructions, then pick a [task prompt](./prompts/README.md).

---

## 📘 Documentation

- [Skills](./docs/skills/README.md) — bundles, individual skills and installation.
- [MCP](./mcp/README.md) — connect Codex, Cursor or Claude Code.
- [Project instructions](./agents/README.md) — shared and language-specific rules.
- [Prompts](./prompts/README.md) — ready-to-use testing tasks.
- [CLI](./docs/cli/README.md) — commands and options.

See the [documentation index](./docs/README.md) for all topics.
