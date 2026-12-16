from pathlib import Path

from pydantic import BaseModel

from qa_agent_kit.libs.files import WriteStatus


class InstructionsSchema(BaseModel):
    language: str
    path: Path


class InstructionsInstallationSchema(BaseModel):
    path: Path
    status: WriteStatus
