from pydantic import BaseSettings, Field
from typing import Optional

class Settings(BaseSettings):
    BOT_TOKEN: str = Field(..., env="BOT_TOKEN")
    ADMIN_PASSWORD: str = Field(..., env="ADMIN_PASSWORD")
    DATABASE_URL: str = Field(..., env="DATABASE_URL")
    LOG_LEVEL: str = Field("INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

