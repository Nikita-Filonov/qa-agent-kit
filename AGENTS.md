# Engineering rules for QA Agent Kit

Read the affected code, its callers and tests before changing a contract. Keep stable design
decisions here. See [CONTRIBUTING.md](CONTRIBUTING.md) for steps to extend the kit.

## Architecture

- The code defines the catalog. Directories and YAML supply the registered content.
- Keep Typer commands in `qa_agent_kit/cli/`. Parse arguments, invoke services and display
  results. Translate expected failures to concise CLI errors without disclosing secrets.
- Keep shared entities, value types and enums in `models/`. They must be usable without
  importing the CLI, services or adapters. Keep private intermediate types with their owner.
- Services coordinate selection, loading, validation, planning and writes. Keep each
  feature's manifests and builders in its service package.
- Adapters own client paths and configuration formats. Each client has a package.
  Share a format implementation only where clients follow the same rules.
- Keep filesystem and YAML utilities in `libs/` independent of languages, clients,
  catalogs and project layout. Pass paths and data explicitly.

## Readability and types

- Keep the main path readable from top to bottom. Use blank lines between logical stages.
  Extract a helper when the operation has a distinct purpose.
- Use instance methods for dependencies or state and class methods for class behavior.
  Use private module functions for stateless details. Avoid pass-through wrappers,
  static methods and speculative abstractions.
- Name operations by intent. Use `validate_*` for guards that raise, `is_*` or `has_*`
  for predicates, `load_*` for I/O, `parse_*` for decoding and `build_*` for assembly.
- Annotate inputs and results. Use `StrEnum` for closed sets and named records for
  composite values such as source and target paths. Prefer frozen dataclasses for
  internal records and Pydantic for external input and validated values.
- Reserve the `Schema` suffix for external formats. Use domain names for entities and
  installation results. Include optional values only when absence has a meaning.
- Use mappings for keyed collections and homogeneous tuples for ordered groups.
  Give records named fields. Keep dynamic document data inside parsers and serializers.
  Validate external values before passing them to a service.

## Catalog and selection

- Register languages, skill names, group membership, clients and MCP servers in code.
  Read selected paths directly. A new directory alone must never change CLI behavior.
- Test catalog and repository agreement in both directions. Reject missing entries,
  duplicate names, mismatched metadata and unregistered groups in content tests.
- Python is the default. Include `base` once, followed by the selected language.
  Reserve `all` for skills. Explicit names select only those skills across groups.
- Add languages through registrations and content. Keep CLI logic language-independent.

## Skills and project instructions

- Each published skill has a workflow, license and manifest. Link required material
  locally from `SKILL.md` and declare it in `skill.yaml`. Include runnable dependencies.
- Copy local assets and declared sources byte for byte. Exclude manifests, generated
  output and private files. Reject conflicting targets, including case-only collisions.
- Keep optional navigation between standards and examples on public repository URLs.
  Validate links, anchors and excerpts in tests. Builders never crawl Markdown, rewrite
  links, resolve Git references or fetch resources.
- Generate project instructions from ordered contexts and sections in `agents.yaml`.
  Keep rules in standard frontmatter. Reject duplicate headings and rules.
- Keep the skill and instruction builders separate. One assembles a file tree and
  the other renders a single document. Both must produce deterministic output.

## MCP and installation

- Pass a validated local or remote connection to the adapter. Resolve instance URLs
  before rendering. Serialize typed entries only inside the client format boundary.
- Preserve unrelated settings and TOML comments. An identical entry leaves the original
  bytes intact. Stop on incompatible entries, duplicate keys or invalid documents.
- Keep credentials as environment references. Never expand them into project files
  or print supplied credentials in diagnostics.
- Validate the complete selection and all conflicts before writes. Dry runs use the
  same plan and create no files or directories.
- Reject unsafe paths and symbolic links. Preserve edits, revalidate before replacement
  and roll back only unchanged files created by the failed installation.

## Content and documentation

- Write public material in English. Use synthetic data and public dependencies.
  Never copy private code, company names, endpoints, credentials or course material.
- Keep user docs focused on commands, choices, prerequisites and observable results.
  Update them when behavior changes. Keep contributor procedures in CONTRIBUTING.md.
- Use Python for general setup examples. Recommend Axiom in Go material and check
  installed versions. Preserve project conventions and align Markdown tables.
- Distinguish configuration installed locally from a verified live MCP connection.

## Verification and CI

- Keep shared fixtures and component suites under `qa_agent_kit/tests/`. Verify client
  documents independently of their serializers. Test dry runs, repeats, conflicts,
  rollback and preservation of user settings.
- Keep packaging declarative. Verify equivalent resources and behavior from a checkout,
  wheel and sdist. Test each skill separately in clean installations.
- Keep routine CI fast. Run lint and tests in parallel, use one Python version on
  Ubuntu and Windows, and include a basic package installation check.
- Run the complete distribution suite against the release archives before upload.
  Keep example runtimes and external infrastructure out of the regular test workflow.

Run the full local checks before handing off a cross-cutting change.

```bash
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest --cov --cov-report=term-missing
```
