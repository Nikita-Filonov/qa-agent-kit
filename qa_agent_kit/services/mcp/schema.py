from pathlib import Path
from typing import Self
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from qa_agent_kit.libs.files import WriteStatus


class MCPDefinitionSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str


class MCPServerSchema(MCPDefinitionSchema):
    command: str | None = None
    args: list[str] = Field(default_factory=list)
    url: str | None = None
    requires_url: bool = False
    bearer_token_env: str | None = None
    header_env: dict[str, str] = Field(default_factory=dict)
    enabled_tools: list[str] | None = None

    @model_validator(mode="after")
    def validate_transport(self) -> Self:
        if self.command is not None:
            if not self.command.strip() or self.url is not None or self.requires_url:
                raise ValueError("Use either a command or a remote URL.")
            return self

        if self.url is None and not self.requires_url:
            raise ValueError("A remote URL is required.")
        if self.args:
            raise ValueError("Command arguments require a command.")

        return self

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: str | None) -> str | None:
        if value is None:
            return None

        parsed = urlsplit(value)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("Use a complete HTTP or HTTPS URL.")
        if parsed.username or parsed.password:
            raise ValueError("Keep credentials in environment variables, not URLs.")

        return value

    @model_validator(mode="after")
    def validate_authentication(self) -> Self:
        if self.command is not None and (self.bearer_token_env or self.header_env):
            raise ValueError("HTTP authentication requires a remote server.")

        headers = {name.lower() for name in self.header_env}
        if self.bearer_token_env and "authorization" in headers:
            raise ValueError("Choose one Authorization mechanism.")

        return self


class MCPPresetSchema(MCPDefinitionSchema):
    servers: list[str] = Field(min_length=1)


class MCPInstallationSchema(BaseModel):
    path: Path
    servers: list[str]
    status: WriteStatus
