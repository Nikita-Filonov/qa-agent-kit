from pydantic import BaseModel, ConfigDict, Field

from qa_agent_kit.libs.files.paths import RelativePath


class SkillFileSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: RelativePath
    target: RelativePath


class SkillManifestSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    standards: list[RelativePath] = Field(default_factory=list)
    examples: list[RelativePath] = Field(default_factory=list)
    files: list[SkillFileSchema] = Field(default_factory=list)
