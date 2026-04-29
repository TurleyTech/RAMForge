from pydantic import BaseModel
import json
from pathlib import Path

class AppConfig(BaseModel):
    api_key: str = ""
    model: str = "claude-sonnet-4-6"
    theme: str = "dark"
    monitor_interval: float = 1.0
    auto_clean_threshold: float = 90.0
    auto_clean_enabled: bool = False
    routine_clean_enabled: bool = False
    routine_clean_interval_minutes: int = 30
    leak_detection_window: int = 10
    minimize_to_tray: bool = True
    start_minimized: bool = False
    log_level: str = "INFO"

    @classmethod
    def load(cls, path: Path) -> "AppConfig":
        if path.exists():
            return cls.model_validate_json(path.read_text())
        config = cls()
        config.save(path)
        return config

    def save(self, path: Path):
        path.write_text(self.model_dump_json(indent=2))
