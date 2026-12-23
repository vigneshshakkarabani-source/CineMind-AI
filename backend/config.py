"""Local settings shared by the launcher and API."""
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.0.0"


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT/".env",extra="ignore")
    app_name: str = "CineMind AI"
    app_env: str = "development"
    api_host: str = "127.0.0.1"
    api_port: int = Field(8000,ge=1,le=65535)
    streamlit_server_port: int = Field(8501,ge=1,le=65535)
    backend_url: str = ""
    cors_origins: str = ""
    request_timeout: int = Field(55,ge=1,le=180)
    log_level: str = "INFO"
    requests_per_minute: int = Field(0,ge=0)

    @property
    def api_url(self):
        return self.backend_url.rstrip("/") or f"http://{self.api_host}:{self.api_port}"
