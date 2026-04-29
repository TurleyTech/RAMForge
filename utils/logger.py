import logging
from pathlib import Path

LOG_DIR = Path(__file__).parent.parent / "logs"

def setup_logging(level: str = "INFO"):
    LOG_DIR.mkdir(exist_ok=True)
    logging.basicConfig(
        level=getattr(logging, level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(LOG_DIR / "ramforge.log", encoding="utf-8"),
            logging.StreamHandler(),
        ]
    )

def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
