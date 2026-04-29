import customtkinter as ctk
import threading
from core.memory_monitor import MemoryMonitor, MemorySnapshot
from ui.chart_widget import MemoryChart
from ui.theme import *

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, parent, monitor: MemoryMonitor, cleaner=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.monitor = monitor
        self.cleaner = cleaner
        self._percentages = []
        self._build_ui()

    def _build_ui(self):
        # Top stats row
        stats_row = ctk.CTkFrame(self, fg_color="transparent")
        stats_row.pack(fill="x", padx=15, pady=(15, 5))

        self.lbl_used = self._stat_card(stats_row, "Used RAM", "0.0 GB", ACCENT)
        self.lbl_free = self._stat_card(stats_row, "Available", "0.0 GB", ACCENT_GREEN)
        self.lbl_pct = self._stat_card(stats_row, "Usage", "0%", ACCENT_ORANGE)
        self.lbl_total = self._stat_card(stats_row, "Total RAM", "0.0 GB", TEXT_SECONDARY)

        # Progress bar
        pb_frame = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=10)
        pb_frame.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(pb_frame, text="Memory Usage", font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(anchor="w", padx=10, pady=(8,2))
        self.progress = ctk.CTkProgressBar(pb_frame, height=20, corner_radius=5,
                                            progress_color=ACCENT, fg_color="#333355")
        self.progress.pack(fill="x", padx=10, pady=(0, 8))
        self.progress.set(0)

        # Chart
        chart_frame = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=10)
        chart_frame.pack(fill="both", expand=True, padx=15, pady=5)
        ctk.CTkLabel(chart_frame, text="RAM History (last 3 min)", font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(anchor="w", padx=10, pady=(8,2))
        self.chart = MemoryChart(chart_frame, fg_color=CARD_BG)
        self.chart.pack(fill="both", expand=True, padx=5, pady=(0, 8))

        # Admin status
        from utils.admin import is_admin
        admin_text = "Admin mode: Full cleanup available" if is_admin() else "Limited mode: Run as Administrator for full cleanup"
        admin_color = ACCENT_GREEN if is_admin() else ACCENT_ORANGE
        ctk.CTkLabel(self, text=admin_text, font=FONT_SMALL, text_color=admin_color).pack(pady=5)

    def _stat_card(self, parent, title: str, value: str, color: str) -> ctk.CTkLabel:
        frame = ctk.CTkFrame(parent, fg_color=CARD_BG, corner_radius=10)
        frame.pack(side="left", expand=True, fill="x", padx=5)
        ctk.CTkLabel(frame, text=title, font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(pady=(8, 2))
        lbl = ctk.CTkLabel(frame, text=value, font=FONT_LARGE, text_color=color)
        lbl.pack(pady=(0, 8))
        return lbl

    def update(self, snap: MemorySnapshot):
        self._percentages.append(snap.percent_used)
        color = ACCENT_GREEN if snap.percent_used < 70 else (ACCENT_ORANGE if snap.percent_used < 85 else ACCENT_RED)
        self.lbl_used.configure(text=f"{snap.used_gb:.1f} GB", text_color=color)
        self.lbl_free.configure(text=f"{snap.available_gb:.1f} GB")
        self.lbl_pct.configure(text=f"{snap.percent_used:.0f}%", text_color=color)
        self.lbl_total.configure(text=f"{snap.total_gb:.1f} GB")
        self.progress.set(snap.percent_used / 100)
        self.progress.configure(progress_color=color)
        self.chart.update_data(self._percentages)
