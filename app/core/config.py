
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings): 

    PINECONE_API_KEY: str
    PINECONE_INDEX_NAME: str

    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-5.6-luna"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
