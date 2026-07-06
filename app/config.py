from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    database_url: str
    log_level: str = "INFO"
    app_version: str = "dev"
    git_commit: str = "dev"

    # Google OAuth
    google_client_id: str = ""
    google_client_secret: str = ""

    # Session cookie signing
    session_secret_key: str = "dev-secret-change-in-production"

    # Base URL of the FastAPI server - used to build the OAuth redirect_uri and CORS origin.
    app_base_url: str = "http://localhost:8000"

    # Base URL of the frontend - used for post-login browser redirects.
    # In development set this to the Vite dev server (e.g. http://localhost:5174).
    # In production this is the same as app_base_url.
    frontend_base_url: str = ""

    @property
    def frontend_origin(self) -> str:
        """Resolved frontend origin - falls back to app_base_url if not set."""
        return self.frontend_base_url or self.app_base_url


settings = Settings()
