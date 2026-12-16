from pathlib import Path

from pydantic import BaseModel, ConfigDict

from qa_agent_kit.libs.files import WriteStatus


class SkillSchema(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    language: str
    directory: Path


class SkillInstallationSchema(BaseModel):
    skill: SkillSchema
    destination: Path
    status: WriteStatus
