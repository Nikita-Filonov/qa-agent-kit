# ⚙️ CLI

Run commands from the kit directory after `uv sync`.

```bash
uv run qa-agent-kit --help
uv run qa-agent-kit mcp install --help
```

---

## 🛠 Commands

| Command                     | Action                                      |
|-----------------------------|---------------------------------------------|
| `skills list`               | List skills and language groups             |
| `skills install`            | Install a bundle or selected skills         |
| `mcp list`                  | List servers and presets                    |
| `mcp install NAME`          | Connect a server                            |
| `mcp install --preset NAME` | Connect a set of servers                    |
| `agents list`               | List instruction languages                  |
| `agents init`               | Create shared + Python project instructions |
| `agents init --language go` | Create shared + Go project instructions     |

---

## 🔧 Options

All installation commands accept `--project PATH` (default: current directory) and `--dry-run`.
The target project must exist. Relative paths are resolved from the current directory.

| Commands                        | Option                               | Default                                    |
|---------------------------------|--------------------------------------|--------------------------------------------|
| `skills install`, `mcp install` | `--agent codex\|cursor\|claude-code` | `codex`                                    |
| `skills install`, `agents init` | `--language NAME`                    | `python`, including shared rules or skills |
| `skills install`                | `--skill NAME` (repeatable)          | Exact names instead of a language bundle   |
| `mcp install`                   | `--preset NAME`                      | A preset instead of a server               |
| `mcp install`                   | `--url URL`                          | Required for instance-specific servers     |

`--language base` installs shared content only. `--language all` is available for skills;
project instructions use one language at a time.

---

## 📄 Results

Output reports `created`, `updated` or `unchanged`. A dry run prints planned changes without
writing. Invalid selections or conflicts exit with code 1 and preserve existing content.
MCP installation keeps unrelated settings and connections. Modified skills and project
instructions require a manual merge before reinstalling.
