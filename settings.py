from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    groq_api_key: str

    groq_model: str = "qwen/qwen3.8-27b"
    embedding_model: str = "BAAI/bge-small-en-v1.5"

    database_url: str = (
        f"sqlite:///{BASE_DIR / 'storage' / 'chatbot.db'}"
    )

    qdrant_path: str = str(BASE_DIR / "qdrant_storage")
    qdrant_collection: str = "enterprise_rag_groq"

    data_dir: str = str(BASE_DIR / "data")

    top_k: int = 5
    chunk_size: int = 800
    chunk_overlap: int = 120

    max_history_messages: int = 50
    summary_trigger_messages: int = 12

    langfuse_enabled: bool = True
    langfuse_public_key: str | None = None
    langfuse_secret_key: str | None = None
    langfuse_host: str = Field(
        default="https://cloud.langfuse.com",
        validation_alias=AliasChoices(
            "LANGFUSE_HOST",
            "LANGFUSE_BASE_URL",
            "langfuse_host",
            "langfuse_base_url",
        ),
    )

    def ensure_directories(self) -> None:

        Path(self.data_dir).mkdir(
            parents=True,
            exist_ok=True,
        )

        Path(self.qdrant_path).mkdir(
            parents=True,
            exist_ok=True,
        )

        (
            BASE_DIR / "storage"
        ).mkdir(
            parents=True,
            exist_ok=True,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:

    settings = Settings()

    settings.ensure_directories()

    return settings