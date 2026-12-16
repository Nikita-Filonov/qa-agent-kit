# 📝 Project Instructions

`AGENTS.md` gives the agent project context: architecture, conventions, tools and verification commands.

---

## 🚀 Usage

```bash
qa-agent-kit agents list
qa-agent-kit agents init
```

The command creates `AGENTS.md` from shared rules and Python conventions.
Update the generated file with your project's commands and paths.

---

## 📂 Languages

Select another language with `--language`:

| Language           | Included instructions                                                                 |
|--------------------|---------------------------------------------------------------------------------------|
| `python` (default) | [Shared rules](../../agents/base/AGENTS.md) + [Python](../../agents/python/AGENTS.md) |
| `go`               | [Shared rules](../../agents/base/AGENTS.md) + [Go](../../agents/go/AGENTS.md)         |
| `base`             | [Shared rules](../../agents/base/AGENTS.md) only                                      |

Go conventions use [Axiom](https://github.com/Nikita-Filonov/axiom).

---

## 🔌 Clients

Codex, Cursor, [GigaCode CLI](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/memory)
and [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/memory/) read `AGENTS.md` directly.
For Claude Code, add this import to your project's `CLAUDE.md`:

```markdown
@AGENTS.md
```

---

## ➕ Add a language

In the kit repository, create `agents/<language>/AGENTS.md` with language-specific conventions, starting at a level-two heading.
Keep shared rules in `base/AGENTS.md`. The language becomes available through `--language` automatically.
