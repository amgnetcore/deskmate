import os


class Config:
    # Database
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "sqlite+aiosqlite:///./tickets.db")

    # Weaviate
    WEAVIATE_URL: str = os.environ["WEAVIATE_URL"]
    WEAVIATE_API_KEY: str = os.environ["WEAVIATE_API_KEY"]

    # Service
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "info")
    ENV: str = os.environ.get("ENV", "development")

    # Auth
    API_KEY: str = os.environ.get("TICKET_API_KEY", "dev-key")

    # Vector search
    SIMILARITY_THRESHOLD: float = float(os.environ.get("SIMILARITY_THRESHOLD", "0.85"))
    EMBEDDING_MODEL: str = os.environ.get("EMBEDDING_MODEL", "all-MiniLM-L6-v2")


config = Config()
