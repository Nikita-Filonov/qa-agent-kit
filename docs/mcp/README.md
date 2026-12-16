# 🔌 MCP Configuration

See the [server catalog and client setup](../../mcp/README.md) to connect a server.
This page describes the YAML definitions used by the installer.

---

## 📄 Server definitions

Each `mcp/<name>.yaml` describes one server. Names must be unique.

```yaml
name: project-docs
description: Project documentation
url: https://docs.example.com/mcp
bearer_token_env: PROJECT_DOCS_TOKEN
```

| Field                 | Purpose                                           |
|-----------------------|---------------------------------------------------|
| `name`, `description` | Server identifier and text shown by `mcp list`    |
| `command`, `args`     | Executable and arguments for a local server       |
| `url`                 | HTTP endpoint for a remote server                 |
| `requires_url`        | Require an instance endpoint through `--url`      |
| `bearer_token_env`    | Environment variable containing the bearer token  |
| `header_env`          | Header names mapped to environment variable names |
| `enabled_tools`       | Codex tool filter; omitted for other clients      |

Choose a local command or a remote endpoint. For instance-specific services, set
`requires_url: true` and pass the full MCP endpoint with `--url` during installation.
See [GitLab setup](./gitlab/README.md) for an example. Remote endpoints use Streamable HTTP;
GigaCode CLI and Qwen Code receive `httpUrl`, while other clients receive `url`.

---

## 🔑 Authentication and runtime

Environment variables must be available to the agent process. The installer writes references
to their names and never copies token values. For OAuth servers, complete login in your client.

Remote connections require network access. Local servers start through the client; the bundled
Node.js connections use `npx` to download their pinned package on first use. Each server's setup
page lists additional requirements.

---

## 📝 Existing configuration

Other settings and servers are preserved. Identical connections are skipped; a same-named
connection with different settings causes an error before writing. TOML comments are retained;
JSON is formatted when new entries are added. Use `--dry-run` to preview the destination.

---

## ➕ Add a server

Add a `.yaml` file to [mcp](../../mcp) and a short setup page under `docs/mcp/`. Link both from
the server catalog. Definitions are validated before installation; the CLI discovers new files
automatically. Client output formats live in [adapters](../../qa_agent_kit/adapters).
