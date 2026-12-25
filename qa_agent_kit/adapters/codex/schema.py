from qa_agent_kit.adapters.base import ServerEntrySchema


class CodexLocalServerSchema(ServerEntrySchema):
    command: str
    args: list[str]
    enabled_tools: list[str] | None = None


class CodexRemoteServerSchema(ServerEntrySchema):
    url: str
    bearer_token_env_var: str | None = None
    env_http_headers: dict[str, str] | None = None
    enabled_tools: list[str] | None = None
