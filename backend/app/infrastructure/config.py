from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # A startup error must not print secret values into the logs.
    model_config = SettingsConfigDict(hide_input_in_errors=True)

    database_url: str = "postgresql+asyncpg://carequeue:carequeue@localhost:5432/carequeue"
    jwt_secret: str = Field(min_length=32)
    session_hours: int = 12
    cookie_secure: bool = False  # set true when served over HTTPS
    hospital_timezone: str = "Asia/Kolkata"
    session_job_enabled: bool = True
    google_api_key: str = ""
    llm_model: str = "gemini-3.5-flash-lite"
    langsmith_api_key: str = ""
    langsmith_project: str = "carequeue"
    chat_messages_per_minute: int = 10
    livekit_url: str = ""
    livekit_api_key: str = ""
    livekit_api_secret: str = ""
    voice_calls_per_minute: int = 3
    voice_calls_per_day: int = 5  # per patient; the free voice credit is small
    voice_call_minutes: float = 5


settings = Settings()
