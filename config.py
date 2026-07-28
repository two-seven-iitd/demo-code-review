"""Application configuration loader."""
import os


class Config:
    def __init__(self):
        self.debug = os.environ.get("DEBUG", "false").lower() == "true"
        self.port = int(os.environ.get("PORT", "8000"))
        self.host = os.environ.get("HOST", "0.0.0.0")
        self.log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
        self.max_connections = int(os.environ.get("MAX_CONNECTIONS", "10"))

    def __repr__(self):
        return (
            f"Config(debug={self.debug}, port={self.port}, "
            f"host={self.host}, log_level={self.log_level})"
        )


def load_config() -> Config:
    return Config()
