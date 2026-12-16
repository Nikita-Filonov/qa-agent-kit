# 📝 Project Instructions

Create one project `AGENTS.md` from shared rules and language conventions.

```bash
uv run qa-agent-kit agents init --project ../my-tests
uv run qa-agent-kit agents init --language go --project ../go-tests
```

---

## 📂 Languages

| Source                       | Contents                                             |
|------------------------------|------------------------------------------------------|
| [base](./base/AGENTS.md)     | Project context, working rules and verification      |
| [python](./python/AGENTS.md) | Python architecture, fixtures, execution and tooling |
| [go](./go/AGENTS.md)         | Go conventions and Axiom test organization           |

Python is the default. The installer combines `base` with the selected language; use
`--language base` for shared rules only. HTTP, gRPC, UI and other task workflows live in skills.

Adapt the resulting file to your project's paths, tools and commands. Existing instructions
are preserved. For Claude Code, add `@AGENTS.md` to the project's `CLAUDE.md`.

See [project instruction documentation](../docs/agents/README.md) for details.
