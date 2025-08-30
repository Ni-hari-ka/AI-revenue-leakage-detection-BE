from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
	secret_key: str = "change-me"
	jwt_algorithm: str = "HS256"
	access_token_exp_minutes: int = 30
	refresh_token_exp_minutes: int = 60 * 24 * 7
	csrf_secret: str = "change-me-too"
	database_url: str = "sqlite+aiosqlite:///./app.db"
	cors_allow_origins: List[str] = ["*"]
	google_client_id: str | None = None
	google_client_secret: str | None = None
	microsoft_client_id: str | None = None
	microsoft_client_secret: str | None = None
	audit_log_enabled: bool = True

	class Config:
		env_file = ".env"

settings = Settings()
