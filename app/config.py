from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    database_path: str = os.getenv("DATABASE_PATH", "./data/campus.sqlite3")
    app_secret: str = os.getenv("APP_SECRET", "local-development-secret")
    session_ttl_seconds: int = int(os.getenv("SESSION_TTL_SECONDS", "900"))

settings = Settings()

