from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://carequeue:carequeue@localhost:5432/carequeue"


settings = Settings()
