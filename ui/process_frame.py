import customtkinter as ctk
import threading
from core.memory_monitor import MemorySnapshot
from core.memory_cleaner import MemoryCleaner
from ui.theme import *

class ProcessFrame(ctk.CTkFrame):
    def __init__(self, parent, monitor, cleaner: MemoryCleaner, claude_client=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.cleaner = cleaner
        self.claude = claude_client
        self._processes = []
        self._sort_key = 'rss'
        self._build_ui()

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(10, 5))
        ctk.CTkLabel(header, text="Processes", font=FONT_LARGE, text_color=TEXT_PRIMARY).pack(side="left")
        ctk.CTkButton(header, text="Trim All User Processes", width=200,
                     fg_color=ACCENT, hover_color="#00aacc",
                     command=self._trim_all).pack(side="right")

        # Sort controls
        sort_frame = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=8)
        sort_frame.pack(fill="x", padx=15, pady=(0, 5))
        ctk.CTkLabel(sort_frame, text="Sort by:", font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(side="left", padx=10)
        for label, key in [("RAM", "rss"), ("Name", "name"), ("PID", "pid")]:
            ctk.CTkButton(sort_frame, text=label, width=70, height=28,
                         fg_color="transparent", border_width=1,
                         command=lambda k=key: self._sort(k)).pack(side="left", padx=3, pady=5)

        # Column headers
        cols = ctk.CTkFrame(self, fg_color="#252545")
        cols.pack(fill="x", padx=15)
        for text, w in [("PID", 70), ("Process Name", 200), ("RAM (MB)", 90), ("RAM %", 70), ("Action", 80)]:
            ctk.CTkLabel(cols, text=text, font=FONT_SMALL, text_color=TEXT_SECONDARY, width=w).pack(side="left", padx=5, pady=5)

        # Scrollable list
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=15, pady=(0, 10))

    def _sort(self, key: str):
        self._sort_key = key
        self._render_processes()

    def _render_processes(self):
        for widget in self.scroll.winfo_children():
            widget.destroy()
        procs = sorted(self._processes, key=lambda p: p.get(self._sort_key, 0), reverse=(self._sort_key == 'rss'))
        for p in procs[:50]:
            row = ctk.CTkFrame(self.scroll, fg_color=CARD_BG, corner_radius=6)
            row.pack(fill="x", pady=2)
            pid = p['pid']
            rss_mb = p['rss'] / (1024**2)
            ctk.CTkLabel(row, text=str(pid), width=70, font=FONT_MONO, text_color=TEXT_SECONDARY).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=p['name'][:28], width=200, font=FONT_MONO, text_color=TEXT_PRIMARY).pack(side="left", padx=5)
            color = ACCENT_RED if rss_mb > 500 else (ACCENT_ORANGE if rss_mb > 200 else TEXT_PRIMARY)
            ctk.CTkLabel(row, text=f"{rss_mb:.1f}", width=90, font=FONT_MONO, text_color=color).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"{p['percent']:.1f}%", width=70, font=FONT_MONO, text_color=TEXT_SECONDARY).pack(side="left", padx=5)
            ctk.CTkButton(row, text="Trim", width=70, height=26,
                         fg_color="#333355", hover_color=ACCENT,
                         command=lambda p=pid: self._trim_one(p)).pack(side="left", padx=5, pady=4)

    def update(self, snap: MemorySnapshot):
        self._processes = snap.processes
        self._render_processes()

    def _trim_one(self, pid: int):
        threading.Thread(target=lambda: self.cleaner.trim_process(pid), daemon=True).start()

    def _trim_all(self):
        threading.Thread(target=self.cleaner.trim_all_working_sets, daemon=True).start()
