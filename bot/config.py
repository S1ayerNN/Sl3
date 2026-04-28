from pydantic_settings import BaseSettings


class BotSettings(BaseSettings):
    TELEGRAM_BOT_TOKEN: str = ""
    API_BASE_URL: str = "http://localhost:8000/api/v1"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }


bot_settings = BotSettings()
