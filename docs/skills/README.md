# 🧩 Skills

Skills guide the agent through a testing task. Each skill bundles its instructions and references
and can be installed independently.

---

## 🚀 Installation

```bash
uv run qa-agent-kit skills list
uv run qa-agent-kit skills install --project ../python-tests
uv run qa-agent-kit skills install --language python --agent cursor --project ../python-tests
uv run qa-agent-kit skills install --skill qa-review-tests --agent claude-code --project ../python-tests
uv run qa-agent-kit skills install --agent gigacode --project ../python-tests
uv run qa-agent-kit skills install --agent qwen-code --project ../python-tests
```

---

## 📦 Bundles

| Group                         | Workflows                                                              |
|-------------------------------|------------------------------------------------------------------------|
| [base](../../skills/base)     | Analysis, scenario design, review, debugging, coverage and refactoring |
| [python](../../skills/python) | UI, HTTP API, gRPC, WebSocket, isolated tests, load tests and CI       |
| [go](../../skills/go)         | Axiom setup, HTTP API, gRPC, isolated tests, refactoring and CI        |

Python is the default. Each language bundle includes `base`. Use `--language base` for shared
workflows or `--language all` for every group. Repeat `--skill` to select exact names instead.

---

## 🔌 Client paths

| Agent | Project directory |
| --- | --- |
| Codex | `.agents/skills/` |
| Cursor | `.cursor/skills/` |
| Claude Code | `.claude/skills/` |
| GigaCode CLI | `.gigacode/skills/` |
| Qwen Code | `.qwen/skills/` |

Complete skill directories are copied. Identical installations are unchanged; a modified skill
causes an error before copying. Review and merge local edits before reinstalling. Use `--dry-run`
to preview the selection.

Ask the agent to use a skill with concrete requirements and paths. See [prompts](../../prompts/README.md)
for task examples.

---

## ➕ Add a skill

Create `skills/<language>/<name>/SKILL.md` with `name` and `description` in YAML frontmatter.
Use a unique name, bundle its references and include a license. Follow a neighboring skill's
structure. New language groups are discovered automatically.
