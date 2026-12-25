# 📝 Project Instructions

`AGENTS.md` gives your agent shared testing rules and language conventions.

---

## 🚀 Usage

```bash
qa-agent-kit agents list
qa-agent-kit agents init
```

The CLI writes one `AGENTS.md`. Add your test paths, setup steps, approved targets
and verification commands under **Project context**. Repeating the command preserves existing edits
and reports a conflict if the file differs.

---

## 📂 Languages

Select a language with `--language`. Python is the default.

| Language | Instructions                              |
| -------- | ----------------------------------------- |
| `base`   | Shared testing rules                      |
| `python` | Shared rules and Python conventions       |
| `go`     | Shared rules and Go conventions for Axiom |

Go conventions use [Axiom](https://github.com/Nikita-Filonov/axiom).

---

## 🔌 Clients

Codex, Cursor, [GigaCode CLI](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/memory)
and [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/memory/) read `AGENTS.md` directly.
For Claude Code, add this import to your project's `CLAUDE.md`:

```markdown
@AGENTS.md
```
