import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    environment: str = os.getenv("ENVIRONMENT", "development")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./nyayaflow.db")
    jwt_secret: str = os.getenv("JWT_SECRET", "local-development-only-secret")
    cors_origins: tuple[str, ...] = tuple(
        origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if origin.strip()
    )
    demo_login_secret: str = os.getenv("DEMO_LOGIN_SECRET", "9999999999")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    def validate(self) -> None:
        if self.environment == "production" and self.jwt_secret == "local-development-only-secret":
            raise RuntimeError("JWT_SECRET must be configured in production")


settings = Settings()
