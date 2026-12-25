# Contributing to QA Agent Kit

Use Python 3.11+ and uv. Run `uv sync --locked` from the repository root. Read the
[engineering rules](AGENTS.md) before changing a shared contract.

## Add a language

1. Register the language in [Language](qa_agent_kit/models/languages.py) and declare
   its bundle in [SKILLS](qa_agent_kit/services/skills/catalog.py).
2. Add project context in `agents/<language>/AGENTS.md`. Select ordered sections in
   `agents/<language>/agents.yaml`. Paths start at `standards/`.
3. Add a standards index and runnable examples under the language's directory.
   Put each reusable rule in the standard's `rules` frontmatter. Keep headings and
   rules unique across the language and base sections.
4. Update the language tables in the [skills](docs/skills/README.md) and
   [instructions](docs/agents/README.md) guides. Verify the resulting bundle and
   generated instructions, including shared content exactly once.

See the [Python manifest](agents/python/agents.yaml) and [fixture rules](standards/python/concepts/fixtures.md).

## Add a skill

Register a [SkillName](qa_agent_kit/models/skills/names.py) in exactly one
[skill group](qa_agent_kit/services/skills/catalog.py). Create
`skills/<language>/<name>/` with a license, `SKILL.md` and `skill.yaml`.
Match the workflow's frontmatter name and language to its registration. Include
a concrete task description. Add one [indexed prompt](prompts/README.md) per skill
with a `Use` line naming the skill in backticks, bracketed inputs and the expected result.

Each skill requires `skill.yaml`, even when it has no dependencies (use `{}`).
Each instruction group requires `agents.yaml` with at least one section.
A missing manifest stops installation and dry runs before any project files are written.

Use links relative to the installed directory. List each required standard in
both the workflow and the manifest. Include runnable examples with their local
imports, test configuration and dependency files.

```yaml
standards:
  - base/principles/assertions.md

examples:
  - python/projects/chat

files:
  - source: prompts/review-tests.md
    target: assets/review.md
```

Standard and example paths start at their respective roots. Custom sources start at
the repository root and targets at the installed skill. The installer leaves out
`skill.yaml`. See the [UI workflow](skills/python/python-write-ui-tests/SKILL.md)
and [its manifest](skills/python/python-write-ui-tests/skill.yaml).

For changes to agent behavior, follow the [evaluation guide](evals/README.md).
Keep a dated record of the task, comparison, misses and any follow-up runs.

## Add a server

Register the [server name](qa_agent_kit/models/mcp/names.py). Use that name in
`mcp/<name>.yaml`, its `name` field and the setup guide at `docs/mcp/<name>/README.md`.
Add the guide to the [MCP index](docs/mcp/README.md).

Choose one connection form. Use `command` and `args` for local servers, `url` for a
fixed endpoint or `requires_url: true` for an instance. Specify environment variable
names in `bearer_token_env` or `header_env`. The optional `enabled_tools` list
applies to Codex. See [GitHub](mcp/github.yaml) and [Allure TestOps](mcp/allure-testops.yaml).

## Add a client

Register the [client](qa_agent_kit/models/agents.py) and its [adapter](qa_agent_kit/adapters/factory.py).
Keep paths and client-specific fields in its adapter package. Reuse the JSON adapter
when its behavior matches. Verify local and remote connections, authentication
references, conflicts, unchanged bytes on repeat and preservation of unrelated settings.
Document the client paths in the skills and MCP guides.

## Verify a change

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest --cov --cov-report=term-missing
```

For a quick run use `uv run pytest -m "not distribution"`. It includes archive
content checks and a clean installation. The default suite also tests every
skill individually from wheel and sdist. Set `QA_KIT_DIST` to a directory containing
one wheel and one sdist to verify existing archives.

Review [packaging rules](pyproject.toml) when adding a resource type or source root.
Follow the [standards guide](standards/README.md#maintaining-the-guide) for links
and excerpts. Run affected [examples](examples/README.md) with their own dependencies.
