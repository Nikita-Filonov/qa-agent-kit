# ⚙️ CLI

Run commands from the kit directory after `uv sync`.

```bash
uv run qa-agent-kit --help
uv run qa-agent-kit mcp install --help
```

---

## 🛠 Commands

| Command | Action |
| --- | --- |
| `skills list` | List skills and language groups |
| `skills install` | Install a language bundle or selected skills |
| `mcp list` | List servers |
| `mcp install NAME` | Add a server connection |
| `agents list` | List instruction languages |
| `agents init` | Create shared + Python project instructions |

---

## 🔧 Options

All installation commands accept `--project PATH` (default: current directory) and `--dry-run`.
The target project must exist. Relative paths are resolved from the current directory.

| Commands                        | Option                      | Default                                  |
|---------------------------------|-----------------------------|------------------------------------------|
| `skills install`, `mcp install` | `--agent NAME`              | `codex`                                  |
| `skills install`, `agents init` | `--language NAME`           | `python`, including shared content       |
| `skills install`                | `--skill NAME` (repeatable) | Exact names instead of a language bundle |
| `mcp install`                   | `--url URL`                 | Required for instance-specific servers   |

Available clients: `codex`, `cursor`, `claude-code`, `gigacode`, `qwen-code`.
See [client setup](../../mcp/README.md#-connect-your-agent) for configuration paths.

`--language base` installs shared content only. `--language all` is available for skills;
project instructions use one language at a time.

---

## 📄 Results

Output reports `created`, `updated` or `unchanged`. A dry run prints planned changes without
writing. Invalid selections or conflicts exit with code 1; invalid command syntax exits with
code 2. Existing content is preserved on conflicts. Modified skills and project instructions
require a manual merge before reinstalling.
