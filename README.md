# QA Agent Kit

<p align="center">
  <img src="./docs/assets/logo.png" alt="QA Agent Kit logo" width="220" />
</p>

🧪 Skills, MCP configurations and project instructions for QA automation.

[![CI](https://github.com/Nikita-Filonov/qa-agent-kit/actions/workflows/workflow-test.yml/badge.svg)](https://github.com/Nikita-Filonov/qa-agent-kit/actions/workflows/workflow-test.yml)
[![codecov](https://codecov.io/gh/Nikita-Filonov/qa-agent-kit/branch/main/graph/badge.svg)](https://codecov.io/gh/Nikita-Filonov/qa-agent-kit)
[![PyPI version](https://img.shields.io/pypi/v/xqa-agent-kit.svg)](https://pypi.org/project/xqa-agent-kit/)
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
- **Standards** — decide what to test, who owns the data and how to verify the outcome.
- **Examples** — run a focused exercise or follow a scenario through a complete project.
- **Prompts** — start common testing tasks with concrete inputs.

---

## 📦 Installation

The CLI requires Python 3.11+. The [examples](./examples/README.md) have separate runtimes.

```bash
pip install xqa-agent-kit
```

---

## 🚀 Quick Start

Run in your test project's directory:

```bash
qa-agent-kit skills install
qa-agent-kit mcp install playwright
qa-agent-kit agents init
```

Python and Codex are the defaults. Use `--agent` to select another client;
see [Skills](./docs/skills/README.md) and [MCP](./docs/mcp/README.md) for setup.

---

## 📘 Documentation

- [Skills](./docs/skills/README.md) — bundles, individual skills and installation.
- [Skill evaluations](./evals/README.md) — comparisons with and without the kit and a local replay.
- [MCP](./docs/mcp/README.md) — available servers and client setup.
- [Project instructions](./docs/agents/README.md) — shared and language-specific rules.
- [Standards](./standards/README.md) — testing principles and language conventions.
- [Examples](./examples/README.md) — runnable Python and Go projects and focused exercises.
- [Prompts](./prompts/README.md) — ready-to-use testing tasks.
- [CLI](./docs/cli/README.md) — commands and options.

See [Contributing](CONTRIBUTING.md) to extend the kit or run the test suite.
