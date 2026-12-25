from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from qa_agent_kit.libs.files.paths import RelativePath

Line = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[^\r\n]+$")]


class StandardMetadataSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rules: list[Line] = Field(min_length=1)


class AgentsSectionSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Line
    standards: list[RelativePath] = Field(min_length=1)


class AgentsManifestSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sections: list[AgentsSectionSchema] = Field(min_length=1)
