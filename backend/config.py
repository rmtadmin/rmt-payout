from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    bot_token: str
    mini_app_url: str = "https://localhost:8000/app"
    secret_key: str = "change-me"
    database_url: str = "sqlite+aiosqlite:///./data/payout.db"

    # Payment provider (any service that implements the payout API)
    payment_provider_url: str = ""
    payment_provider_key: str = ""

    model_config = {"env_file": ".env"}


settings = Settings()
