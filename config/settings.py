"""Where Mada runs. Override with an environment variable if needed."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    api_url: str = os.environ.get("MADA_API_URL", "http://localhost:3001")


settings: Settings = Settings()
