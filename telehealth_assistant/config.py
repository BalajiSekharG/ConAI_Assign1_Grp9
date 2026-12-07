"""Runtime configuration loaded from environment variables (and an optional .env file)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


def load_dotenv(path: Path | None = None) -> None:
    """Minimal .env loader: KEY=VALUE lines; existing environment variables win."""
    env_path = path or PROJECT_ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except ValueError:
        return default


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    data_dir: Path = DATA_DIR
    db_path: str = field(default_factory=lambda: os.environ.get("TELEHEALTH_DB_PATH", str(PROJECT_ROOT / "runtime" / "sessions.db")))
    intent_threshold: float = field(default_factory=lambda: _float("INTENT_CONFIDENCE_THRESHOLD", 0.40))
    min_speed_mbps: float = field(default_factory=lambda: _float("MIN_SPEED_MBPS", 1.5))
    join_window_before_min: int = field(default_factory=lambda: _int("JOIN_WINDOW_BEFORE_MIN", 15))
    join_window_after_min: int = field(default_factory=lambda: _int("JOIN_WINDOW_AFTER_MIN", 30))
    max_input_chars: int = field(default_factory=lambda: _int("MAX_INPUT_CHARS", 500))
    max_troubleshoot_attempts: int = field(default_factory=lambda: _int("MAX_TROUBLESHOOT_ATTEMPTS", 2))
    host: str = field(default_factory=lambda: os.environ.get("HOST", "127.0.0.1"))
    port: int = field(default_factory=lambda: _int("PORT", 8000))
    gemini_api_key: str = field(default_factory=lambda: os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "")
    gemini_model: str = field(default_factory=lambda: os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"))


def get_settings() -> Settings:
    load_dotenv()
    return Settings()
