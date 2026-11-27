from pathlib import Path
import os

import toml
from dotenv import load_dotenv


class Config:
    """
    Loads project configuration from
    .env and config.toml.
    """

    def __init__(self):

        # Project Root
        self.PROJECT_ROOT = Path(__file__).resolve().parent.parent

        # Load Environment Variables
        load_dotenv(self.PROJECT_ROOT / ".env")

        # Load TOML Configuration
        self.config = toml.load(self.PROJECT_ROOT / "config.toml")

        # --------------------------------------------------
        # Environment Variables
        # --------------------------------------------------
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
        if not self.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not found in .env")

        # --------------------------------------------------
        # Model Configuration
        # --------------------------------------------------
        self.MODELS = self.config["models"]

        # --------------------------------------------------
        # Retry Configuration
        # --------------------------------------------------
        self.RETRY = self.config["retry"]

        # --------------------------------------------------
        # Rate Limit Configuration
        # --------------------------------------------------
        self.RATE_LIMIT = self.config["rate_limit"]

        # --------------------------------------------------
        # Token Limits
        # --------------------------------------------------
        self.TOKEN_LIMIT = self.config["token_limit"]

        # --------------------------------------------------
        # Cost Tracking
        # --------------------------------------------------
        self.COST = self.config["cost"]

        # --------------------------------------------------
        # Logging
        # --------------------------------------------------
        self.LOGGING = self.config["logging"]

        # --------------------------------------------------
        # Project Paths
        # --------------------------------------------------
        self.PATHS = self.config["paths"]

config = Config()