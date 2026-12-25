# ⚙️ CLI

After [installation](../../README.md#-installation), run commands in your test project's directory.

```bash
qa-agent-kit --help
qa-agent-kit mcp install --help
```

---

## 🛠 Commands

| Command            | Action                                       |
| ------------------ | -------------------------------------------- |
| `skills list`      | List skills and language groups              |
| `skills install`   | Install a language bundle or selected skills |
| `mcp list`         | List MCP servers                             |
| `mcp install NAME` | Add a server connection                      |
| `agents list`      | List instruction languages                   |
| `agents init`      | Create project instructions                  |

---

## 🔧 Options

| Commands                        | Option            | Purpose                                                    |
| ------------------------------- | ----------------- | ---------------------------------------------------------- |
| All installation commands       | `--project PATH`  | Existing target project; defaults to the current directory |
| All installation commands       | `--dry-run`       | Preview changes without writing                            |
| `skills install`, `mcp install` | `--agent NAME`    | Target client; defaults to `codex`                         |
| `skills install`, `agents init` | `--language NAME` | Language; defaults to `python`                             |
| `skills install`                | `--skill NAME`    | Select an individual skill; repeat for multiple skills     |
| `mcp install`                   | `--url URL`       | MCP endpoint for an instance-specific server               |

To target another project:

```bash
qa-agent-kit skills install --project ./python-tests
```

Relative paths are resolved from the current directory. `--skill` selects exactly the
requested names, even across groups. `--language all` installs every registered skill.
Project instructions accept a single language or `base`.
See [Skills](../skills/README.md), [MCP](../mcp/README.md) and
[Project instructions](../agents/README.md) for available clients and languages.

---

## 📄 Installation behavior

Commands report `created`, `updated` or `unchanged`. Repeating an identical installation leaves files unchanged.
Existing skills and project instructions with local edits require a manual merge.
MCP installation preserves other settings and stops if a same-named server has different settings.

If another installation is updating the same file, retry when it finishes. After an
interruption, remove the reported empty lock directory only when no installer is running.

Invalid selections and conflicts exit with code 1. Invalid command syntax exits with code 2.
