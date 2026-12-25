from pydantic import PositiveFloat
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="COURSES_")
    grpc_address: str = "127.0.0.1:9100"
    timeout: PositiveFloat = 3


settings = Settings()
