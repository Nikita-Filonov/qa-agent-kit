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
- 🔬 [How we evaluate skills](#-how-we-evaluate-skills)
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

## 🔬 How we evaluate skills

On 2026-12-25, agents tackled 18 paired tasks covering 19 skills. Each pair started
with the same project and contract. The Kit group also received skills and a generated
`AGENTS.md`. These results cover the initial solutions only.

| Metric                   | Without Kit | With Kit |
| ------------------------ | ----------- | -------- |
| Primary defects detected | 96/97       | 96/97    |
| Blind review wins        | 2/18        | 14/18    |

Two reviews ended in a tie. Both groups missed the same reset after a rejected update.

[Method](./evals/README.md) · [Full report](./evals/2026-12-25/README.md) ·
[Replay the missed defect](./evals/2026-12-25/README.md#replay-the-card-update)

---

## 📘 Documentation

- [Skills](./docs/skills/README.md) — bundles, individual skills and installation.
- [MCP](./docs/mcp/README.md) — available servers and client setup.
- [Project instructions](./docs/agents/README.md) — shared and language-specific rules.
- [Standards](./standards/README.md) — testing principles and language conventions.
- [Examples](./examples/README.md) — runnable Python and Go projects and focused exercises.
- [Prompts](./prompts/README.md) — ready-to-use testing tasks.
- [CLI](./docs/cli/README.md) — commands and options.

See [Contributing](CONTRIBUTING.md) to extend the kit or run the test suite.
