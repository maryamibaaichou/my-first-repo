import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Flight Aviation Text-to-SQL API"

    # Anthropic Configuration
    ANTHROPIC_API_KEY: str = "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"

    # Hive Metastore Configuration
    HMS_HOST: str = "localhost"
    HMS_PORT: int = 9083

    # Hive Server Configuration
    HIVE_SERVER_HOST: str = "localhost"
    HIVE_SERVER_PORT: int = 10000
    HIVE_USERNAME: str = "haji"
    HIVE_DATABASE: str = "aviation"


settings = Settings()
