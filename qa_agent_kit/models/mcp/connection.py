from typing import Annotated, Self
from urllib.parse import parse_qsl, urlsplit

from pydantic import (
    AnyHttpUrl,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from qa_agent_kit.models.mcp.names import MCPServerName

VariableName = Annotated[str, StringConstraints(pattern=r"^[A-Za-z_][A-Za-z0-9_]*$")]
HeaderName = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9!#$%&'*+.^_`|~-]+$")]
_CREDENTIAL_KEYS = {"auth", "authorization", "key", "sig"}
_CREDENTIAL_SUFFIXES = ("token", "secret", "password", "apikey", "signature")


def _is_credential_key(key: str) -> bool:
    normalized = key.casefold().replace("-", "").replace("_", "")
    return normalized in _CREDENTIAL_KEYS or normalized.endswith(_CREDENTIAL_SUFFIXES)


class _Server(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, frozen=True)

    name: MCPServerName
    description: str = Field(min_length=1)
    enabled_tools: list[str] | None = None


class LocalServer(_Server):
    command: str
    args: list[str] = Field(default_factory=list)

    @field_validator("command")
    @classmethod
    def validate_command(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Use either a command or a remote URL.")
        return value


class HTTPServer(_Server):
    bearer_token_env: VariableName | None = None
    header_env: dict[HeaderName, VariableName] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_headers(self) -> Self:
        headers = {name.lower() for name in self.header_env}
        if len(headers) != len(self.header_env):
            raise ValueError("HTTP header names must be unique regardless of case.")
        if self.bearer_token_env and "authorization" in headers:
            raise ValueError("Choose one Authorization mechanism.")
        return self


class RemoteServer(HTTPServer):
    url: str

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        if "\\" in value or any(char.isspace() or ord(char) < 32 for char in value):
            raise ValueError("Invalid character in endpoint.")

        parsed = urlsplit(value)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.port == 0:
            raise ValueError("Use a complete HTTP or HTTPS URL.")
        if parsed.netloc.endswith(":") or parsed.fragment:
            raise ValueError("Invalid endpoint port or fragment.")

        # Validate the host without rewriting the endpoint stored in the client.
        AnyHttpUrl(value)
        query = parse_qsl(parsed.query, keep_blank_values=True)
        if parsed.username is not None or any(_is_credential_key(key) for key, _ in query):
            raise ValueError("Keep credentials in environment variables.")

        return value


MCPConnection = LocalServer | RemoteServer
