from pathlib import Path

from pydantic import PositiveInt
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TASKS_")
    frontend: Path = Path(__file__).parent / "target" / "frontend"
    timeout_ms: PositiveInt = 5000


settings = Settings()
