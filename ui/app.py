import customtkinter as ctk
import threading
from core.memory_monitor import MemoryMonitor, MemorySnapshot
from core.memory_cleaner import MemoryCleaner
from core.leak_detector import LeakDetector
from ai.claude_client import ClaudeClient
from ui.dashboard_frame import DashboardFrame
from ui.process_frame import ProcessFrame
from ui.ai_chat_frame import AIChatFrame
from ui.settings_frame import SettingsFrame
from ui.tray_icon import TrayIcon
from ui.theme import *
from utils.config import AppConfig

class RAMForgeApp(ctk.CTk):
    def __init__(self, config: AppConfig):
        super().__init__()
        self.config = config
        self.title("RAMForge - AI Memory Optimizer")
        self.geometry("1150x720")
        self.minsize(900, 600)
        ctk.set_appearance_mode(config.theme)
        ctk.set_default_color_theme("blue")
        self.configure(fg_color=DARK_BG)

        # Services
        self.monitor = MemoryMonitor(interval=config.monitor_interval)
        self.cleaner = MemoryCleaner()
        self.leak_detector = LeakDetector(window_minutes=config.leak_detection_window)
        self.claude = ClaudeClient(config.api_key, config.model) if config.api_key else None

        self._build_ui()

        self.monitor.on_update(self._on_update)
        self.monitor.start()

        self.tray = TrayIcon(self)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Auto-clean check
        if config.auto_clean_enabled:
            self._start_auto_clean()

        self._routine_timer = None
        if config.routine_clean_enabled:
            self._schedule_routine_clean()

    def _build_ui(self):
        # Left sidebar
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=CARD_BG)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # App title
        ctk.CTkLabel(sidebar, text="RAM", font=("Segoe UI", 28, "bold"), text_color=ACCENT).pack(pady=(20, 0))
        ctk.CTkLabel(sidebar, text="Forge", font=("Segoe UI", 28, "bold"), text_color=TEXT_PRIMARY).pack(pady=(0, 5))
        ctk.CTkLabel(sidebar, text="AI Memory Optimizer", font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(pady=(0, 20))

        # Nav buttons
        self._nav_btns = {}
        for name, label in [("dashboard", "Dashboard"), ("processes", "Processes"), ("ai", "AI Assistant"), ("settings", "Settings")]:
            btn = ctk.CTkButton(
                sidebar, text=label, height=45, font=FONT_MEDIUM,
                fg_color="transparent", hover_color="#333355",
                anchor="w", command=lambda n=name: self.show_frame(n)
            )
            btn.pack(fill="x", padx=10, pady=2)
            self._nav_btns[name] = btn

        # RAM usage mini-display in sidebar
        ctk.CTkLabel(sidebar, text="", text_color=TEXT_SECONDARY).pack(expand=True)
        self.sidebar_pct = ctk.CTkLabel(sidebar, text="0%", font=("Segoe UI", 32, "bold"), text_color=ACCENT)
        self.sidebar_pct.pack(pady=(5, 2))
        self.sidebar_bar = ctk.CTkProgressBar(sidebar, height=8, corner_radius=4, progress_color=ACCENT)
        self.sidebar_bar.pack(fill="x", padx=15, pady=(0, 5))
        self.sidebar_bar.set(0)
        ctk.CTkLabel(sidebar, text="RAM Usage", font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(pady=(0, 10))

        # Smart Clean button (always visible)
        self.btn_clean = ctk.CTkButton(
            sidebar, text="Smart Clean", height=55,
            font=("Segoe UI", 16, "bold"),
            fg_color=ACCENT_GREEN, hover_color="#00cc77",
            command=self._on_smart_clean
        )
        self.btn_clean.pack(fill="x", padx=10, pady=(5, 20))

        # Content area
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color=DARK_BG)
        self.content.pack(side="right", fill="both", expand=True)

        # Frames
        self.frames = {
            "dashboard": DashboardFrame(self.content, self.monitor, self.cleaner),
            "processes": ProcessFrame(self.content, self.monitor, self.cleaner, self.claude),
            "ai": AIChatFrame(self.content, self.claude, self.monitor),
            "settings": SettingsFrame(self.content, self.config),
        }
        self.show_frame("dashboard")

    def show_frame(self, name: str):
        for n, f in self.frames.items():
            f.pack_forget()
            self._nav_btns[n].configure(fg_color="transparent")
        self.frames[name].pack(fill="both", expand=True)
        self._nav_btns[name].configure(fg_color="#333355")

    def _on_update(self, snap: MemorySnapshot):
        self.after(0, lambda: self._update_ui(snap))
        self.leak_detector.update(snap.processes)

    def _update_ui(self, snap: MemorySnapshot):
        pct = snap.percent_used
        color = ACCENT_GREEN if pct < 70 else (ACCENT_ORANGE if pct < 85 else ACCENT_RED)
        self.sidebar_pct.configure(text=f"{pct:.0f}%", text_color=color)
        self.sidebar_bar.set(pct / 100)
        self.sidebar_bar.configure(progress_color=color)
        for frame in self.frames.values():
            if hasattr(frame, 'update'):
                try:
                    frame.update(snap)
                except Exception:
                    pass

        # Auto-clean check
        if self.config.auto_clean_enabled and pct >= self.config.auto_clean_threshold:
            self._trigger_auto_clean()

    def _on_smart_clean(self):
        self.btn_clean.configure(state="disabled", text="Cleaning...")
        def do():
            results = self.cleaner.smart_clean()
            self.after(0, lambda: self._show_clean_result(results))
        threading.Thread(target=do, daemon=True).start()

    def _show_clean_result(self, results: dict):
        freed = results.get('freed_mb', 0)
        msg = f"Freed {freed:.0f} MB" if freed > 0 else "Working set trim complete"
        self.btn_clean.configure(state="normal", text=f"Cleaned! {msg}")
        self.after(3000, lambda: self.btn_clean.configure(text="Smart Clean"))
        try:
            self.tray.notify("RAMForge", msg)
        except Exception:
            pass

    def _trigger_auto_clean(self):
        if not hasattr(self, '_last_auto_clean'):
            self._last_auto_clean = 0
        import time
        if time.time() - self._last_auto_clean > 120:  # at most every 2 min
            self._last_auto_clean = time.time()
            threading.Thread(target=self.cleaner.smart_clean, daemon=True).start()

    def _start_auto_clean(self):
        pass  # Auto-clean is triggered in _update_ui

    def _schedule_routine_clean(self):
        interval_ms = int(self.config.routine_clean_interval_minutes * 60 * 1000)
        self._routine_timer = self.after(interval_ms, self._run_routine_clean)

    def _run_routine_clean(self):
        threading.Thread(target=self._do_routine_clean, daemon=True).start()

    def _do_routine_clean(self):
        results = self.cleaner.smart_clean()
        freed = results.get('freed_mb', 0)
        try:
            self.tray.notify("RAMForge", f"Routine clean: freed {freed:.0f} MB")
        except Exception:
            pass
        if self.config.routine_clean_enabled:
            self.after(0, self._schedule_routine_clean)

    def _on_close(self):
        self.monitor.stop()
        self.tray.stop()
        self.destroy()
