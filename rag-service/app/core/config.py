import os


class Config:
    # All env vars in one place — no os.environ scattered across the codebase.
    # Raises KeyError at startup if a required var is missing, which is
    # intentional: fail fast rather than fail on first request.
    WEAVIATE_URL: str = os.environ["WEAVIATE_URL"]
    WEAVIATE_API_KEY: str = os.environ["WEAVIATE_API_KEY"]
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "info")
    ENV: str = os.environ.get("ENV", "development")


config = Config()
