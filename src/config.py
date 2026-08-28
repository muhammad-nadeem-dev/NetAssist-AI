from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    groq_api_key: str = os.getenv(
        "GROQ_API_KEY",
        ""
    ).strip()

    groq_model: str = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-20b"
    ).strip()

    groq_base_url: str = os.getenv(
        "GROQ_BASE_URL",
        "https://api.groq.com/openai/v1"
    ).strip()

    local_embedding_model: str = os.getenv(
        "LOCAL_EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2"
    ).strip()

    database_path: str = os.getenv(
        "DATABASE_PATH",
        "data/netassist.db"
    ).strip()

    upload_dir: str = os.getenv(
        "UPLOAD_DIR",
        "uploads"
    ).strip()

    report_dir: str = os.getenv(
        "REPORT_DIR",
        "reports"
    ).strip()

    knowledge_base_dir: str = os.getenv(
        "KNOWLEDGE_BASE_DIR",
        "knowledge_base"
    ).strip()

    @property
    def api_ready(self) -> bool:
        return (
            bool(self.groq_api_key)
            and self.groq_api_key != "your_groq_api_key_here"
        )

    def ensure_directories(self) -> None:
        Path(self.database_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        Path(self.upload_dir).mkdir(
            parents=True,
            exist_ok=True
        )

        Path(self.report_dir).mkdir(
            parents=True,
            exist_ok=True
        )

        Path(self.knowledge_base_dir).mkdir(
            parents=True,
            exist_ok=True
        )


settings = Settings()
settings.ensure_directories()
