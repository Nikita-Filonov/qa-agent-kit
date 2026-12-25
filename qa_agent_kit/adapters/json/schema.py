from typing import Literal

from pydantic import Field

from qa_agent_kit.adapters.base import ServerEntrySchema


class JSONLocalServerSchema(ServerEntrySchema):
    command: str
    args: list[str]
    type: Literal["stdio"] | None = None


class JSONRemoteServerSchema(ServerEntrySchema):
    url: str
    headers: dict[str, str] | None = None
    type: Literal["http"] | None = None


class SettingsRemoteServerSchema(ServerEntrySchema):
    http_url: str = Field(serialization_alias="httpUrl")
    headers: dict[str, str] | None = None
