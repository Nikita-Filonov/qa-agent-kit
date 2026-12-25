from pydantic import PositiveFloat
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CHAT_")
    http_url: str = "http://127.0.0.1:8100"
    ws_url: str = "ws://127.0.0.1:8100"
    timeout: PositiveFloat = 3


settings = Settings()
