import os
from pydantic_settings import BaseSettings, SettingsConfigDict

# 현재 파일(config.py)의 위치를 기준으로 .env 파일의 절대 경로를 계산합니다.
current_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(current_dir, ".env")


class Settings(BaseSettings):
    OPENAI_API_KEY: str
    JWT_SECRET_KEY: str

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
        env_file_encoding="utf-8-sig",
    )


# .env 파일을 읽어서 환경변수를 채움
settings = Settings()
