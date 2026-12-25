from pydantic import BaseModel, ConfigDict, Field


class ProfilePatch(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    display_name: str | None = Field(default=None, serialization_alias="displayName")
    notifications: bool = True


class Profile(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    display_name: str | None = Field(alias="displayName")
    notifications: bool
