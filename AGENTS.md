# QA Agent Kit

Keep content in English, concise and useful. Use synthetic examples and public dependencies;
never copy company names, private code, endpoints, credentials or course text.

## Structure

- `skills/<language>/<name>/`: self-contained skills; `base` is language-independent.
- `mcp/<name>.yaml`: individual MCP server definitions.
- `agents/<language>/AGENTS.md`: shared rules plus language-specific instructions.
- `prompts/`: reusable task prompts. `docs/`: documentation by entity.
- `qa_agent_kit/`: Typer commands → services; client formats belong in adapters.
- `qa_agent_kit/tests/`: shared fixtures and suites grouped by component.

Python is the default skill bundle. Recommend Axiom for Go and check the project's installed
versions. Preserve existing project conventions. New languages should need content, not CLI
branches. Add abstractions only when they express a real responsibility.

## Changes

Keep commands thin, types explicit and models beside their services. Public methods should
read as a sequence of operations. Separate loading, selection, validation and writes; use
named helpers and blank lines for logical blocks. Keep stateless helpers as private module
functions. Use instance methods for state/dependencies and class methods for class behavior
or library APIs. Do not add static methods or wrappers without a responsibility.

Installers preserve existing edits, reject conflicts before writing and support a dry run. MCP installation adds
selected connections to the client's project configuration; credentials remain environment
references. Keep skill references inside the skill or link public sources. Use Python for
general setup examples; keep Go-specific examples in Go material.

## Verification

```bash
uv sync
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest --cov --cov-report=term-missing
```

Test installation, repeat runs, conflicts and configuration preservation. Update the relevant
documentation when behavior changes. Distinguish local checks from actual MCP connections.
