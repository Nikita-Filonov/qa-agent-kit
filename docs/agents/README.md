# 📝 Project Instructions

`AGENTS.md` holds lasting project context: architecture, tools, paths and verification commands.
Task-specific testing procedures are provided by skills.

---

## 🚀 Usage

```bash
uv run qa-agent-kit agents list
uv run qa-agent-kit agents init --language python --project ../python-tests
uv run qa-agent-kit agents init --language base --project ../python-tests --dry-run
```

---

## 🧩 Composition

| Selection          | Included sources                                                              |
|--------------------|-------------------------------------------------------------------------------|
| `python` (default) | [base](../../agents/base/AGENTS.md) + [python](../../agents/python/AGENTS.md) |
| `go`               | [base](../../agents/base/AGENTS.md) + [go](../../agents/go/AGENTS.md)         |
| `base`             | Shared rules only                                                             |

The result is a single `AGENTS.md` in the target project. Update its project context with
actual commands and paths. Go conventions recommend [Axiom](https://github.com/Nikita-Filonov/axiom).

An identical file is left unchanged. If existing instructions differ, the command stops;
merge the relevant rules manually. `--dry-run` checks the selection and destination without writing.

---

## 🔌 Agent setup

Codex, Cursor, [GigaCode CLI](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/memory)
and [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/memory/) read the project's
`AGENTS.md`. For Claude Code, add this import to `CLAUDE.md`:

```markdown
@AGENTS.md
```

The kit creates `AGENTS.md`; it does not edit `CLAUDE.md`.

---

## ➕ Add a language

Create `agents/<language>/AGENTS.md` with language-specific conventions, starting at a level-two
heading. Keep common rules in `base/AGENTS.md`. The new language appears in `agents list` and can
be selected with `--language` without changing the CLI.
