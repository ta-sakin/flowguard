from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://flowguard:flowguard@postgres:5432/flowguard"
    redis_url: str = "redis://redis:6379/0"
    mcp_server_url: str = "http://mcp_server:8001/sse"
    primary_model: str = "openai:gpt-4o-mini"
    fallback_model: str = "google-gla:gemini-2.5-flash"
    hitl_confidence_threshold: float = 0.75
    otel_service_name: str = "flowguard-engine"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
