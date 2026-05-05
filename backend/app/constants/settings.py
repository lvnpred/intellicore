from pydantic import Field
from pydantic_settings import BaseSettings


class AppSettings(BaseSettings):
    LOG_LEVEL: str = Field("INFO", description="Logging verbosity (DEBUG/INFO/WARNING/ERROR)")
    ALLOWED_ORIGINS: list[str] = Field(
        default=["http://localhost:5173", "http://localhost:4173"],
        description="Allowed CORS origins",
    )
    API_PREFIX: str = Field("/api", description="Global API route prefix")

    class Config:
        env_file = [".env", "../.env"]
        extra = "ignore"


settings = AppSettings()
