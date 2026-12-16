# QA Agent Kit

🧪 Skills, MCP configurations and project instructions for QA automation.

[![CI](https://github.com/Nikita-Filonov/qa-agent-kit/actions/workflows/checks.yml/badge.svg)](https://github.com/Nikita-Filonov/qa-agent-kit/actions/workflows/checks.yml)
[![codecov](https://codecov.io/gh/Nikita-Filonov/qa-agent-kit/branch/main/graph/badge.svg)](https://codecov.io/gh/Nikita-Filonov/qa-agent-kit)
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
Supports **Codex**, **Cursor**, **Claude Code**, **GigaCode CLI** and **Qwen Code**,
with **Python** and **Go** skills.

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

Run from the kit directory. `--project` points to your existing Python test project.

```bash
uv run qa-agent-kit skills install --language python --project ../python-tests
uv run qa-agent-kit mcp install playwright --project ../python-tests
uv run qa-agent-kit agents init --language python --project ../python-tests
```

Python and Codex are the defaults. Select another client with `--agent`;
see [client setup](./mcp/README.md#-connect-your-agent) for names, commands and configuration paths.
Playwright needs Node.js and a browser; see [server setup](./docs/mcp/playwright/README.md).

Use `--dry-run` to preview changes. Existing edits are preserved. Adapt the generated
[project instructions](./docs/agents/README.md), then choose a [task prompt](./prompts/README.md).

---

## 📘 Documentation

- [Skills](./docs/skills/README.md) — bundles, individual skills and installation.
- [MCP](./mcp/README.md) — available servers and client setup.
- [Project instructions](./agents/README.md) — shared and language-specific rules.
- [Prompts](./prompts/README.md) — ready-to-use testing tasks.
- [CLI](./docs/cli/README.md) — commands and options.

See the [documentation index](./docs/README.md) for all topics.
