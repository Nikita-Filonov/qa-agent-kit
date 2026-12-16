# 🧩 Skills

Reusable workflows for analyzing projects, designing scenarios, writing, reviewing and debugging tests.
Each skill contains its instructions and references.

---

## 🚀 Installation

```bash
qa-agent-kit skills list
qa-agent-kit skills install
qa-agent-kit skills install --skill qa-review-tests
```

Python is the default bundle. Use `--language go` for Go, or repeat `--skill` to select individual skills.

---

## 📦 Bundles

| Group                         | Workflows                                                              |
|-------------------------------|------------------------------------------------------------------------|
| [base](../../skills/base)     | Analysis, scenario design, review, debugging, coverage and refactoring |
| [python](../../skills/python) | UI, HTTP API, gRPC, WebSocket, isolated tests, load tests and CI       |
| [go](../../skills/go)         | Axiom setup, HTTP API, gRPC, isolated tests, refactoring and CI        |

Each language bundle includes `base`. Use `--language base` for shared workflows or `--language all`
for every group.

---

## 🔌 Clients

Select the client with `--agent`:

```bash
qa-agent-kit skills install --agent cursor
```

| Agent           | `--agent`     | Project directory   |
|-----------------|---------------|---------------------|
| Codex (default) | `codex`       | `.agents/skills/`   |
| Cursor          | `cursor`      | `.cursor/skills/`   |
| Claude Code     | `claude-code` | `.claude/skills/`   |
| GigaCode CLI    | `gigacode`    | `.gigacode/skills/` |
| Qwen Code       | `qwen-code`   | `.qwen/skills/`     |

Ask the agent to use a skill with concrete requirements and paths.
See [prompts](../../prompts/README.md) for examples.

---

## ➕ Add a skill

In the kit repository, create `skills/<language>/<name>/SKILL.md` with `name` and `description` in YAML frontmatter.
Use a unique name, bundle its references and include a license. Follow a neighboring skill's structure.
New language groups are discovered automatically.
