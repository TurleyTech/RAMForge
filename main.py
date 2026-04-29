import sys
from pathlib import Path
from utils.logger import setup_logging
from utils.config import AppConfig
from utils.admin import is_admin

def main():
    config_path = Path(__file__).parent / "config.json"
    config = AppConfig.load(config_path)
    setup_logging(config.log_level)

    from utils.logger import get_logger
    log = get_logger("main")
    log.info(f"RAMForge starting | Admin: {is_admin()} | Python: {sys.version}")

    import customtkinter as ctk
    from ui.app import RAMForgeApp

    app = RAMForgeApp(config)
    app.mainloop()

if __name__ == "__main__":
    main()
