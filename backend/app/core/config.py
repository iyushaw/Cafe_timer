from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "EEO Controller"
    debug: bool = False

    redis_url: str = "redis://localhost:6379/0"
    database_url: str = "sqlite+aiosqlite:///data/eeo.db"

    grpc_host: str = "0.0.0.0"
    grpc_port: int = 50051

    cert_server_url: str = "http://nginx:8443"

    oidc_provider: str = ""
    oidc_client_id: str = ""
    oidc_client_secret: str = ""
    oidc_issuer: str = ""
    oidc_jwks_uri: str = ""

    sentry_dsn: str | None = None
    log_level: str = "INFO"

    model_config = {"env_prefix": "EEO_", "env_file": ".env"}


settings = Settings()
