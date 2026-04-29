import customtkinter as ctk
from utils.config import AppConfig
from pathlib import Path
from ui.theme import *

class SettingsFrame(ctk.CTkFrame):
    def __init__(self, parent, config: AppConfig, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.config = config
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text="Settings", font=FONT_LARGE, text_color=ACCENT).pack(pady=(15, 10))

        card = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=10)
        card.pack(fill="x", padx=20, pady=5)

        # API Key
        ctk.CTkLabel(card, text="Claude API Key", font=FONT_MEDIUM, text_color=TEXT_SECONDARY).pack(anchor="w", padx=15, pady=(12, 2))
        self.api_entry = ctk.CTkEntry(card, show="*", font=FONT_MONO, fg_color="#252545")
        self.api_entry.pack(fill="x", padx=15, pady=(0, 8))
        if self.config.api_key:
            self.api_entry.insert(0, self.config.api_key)

        # Theme
        ctk.CTkLabel(card, text="Theme", font=FONT_MEDIUM, text_color=TEXT_SECONDARY).pack(anchor="w", padx=15, pady=(8, 2))
        self.theme_var = ctk.StringVar(value=self.config.theme)
        theme_frame = ctk.CTkFrame(card, fg_color="transparent")
        theme_frame.pack(anchor="w", padx=15, pady=(0, 8))
        ctk.CTkRadioButton(theme_frame, text="Dark", variable=self.theme_var, value="dark").pack(side="left", padx=5)
        ctk.CTkRadioButton(theme_frame, text="Light", variable=self.theme_var, value="light").pack(side="left", padx=5)

        # Auto-clean threshold
        ctk.CTkLabel(card, text="Auto-clean threshold (%)", font=FONT_MEDIUM, text_color=TEXT_SECONDARY).pack(anchor="w", padx=15, pady=(8, 2))
        thresh_frame = ctk.CTkFrame(card, fg_color="transparent")
        thresh_frame.pack(fill="x", padx=15, pady=(0, 8))
        self.thresh_slider = ctk.CTkSlider(thresh_frame, from_=70, to=99, number_of_steps=29)
        self.thresh_slider.set(self.config.auto_clean_threshold)
        self.thresh_slider.pack(side="left", fill="x", expand=True)
        self.thresh_lbl = ctk.CTkLabel(thresh_frame, text=f"{self.config.auto_clean_threshold:.0f}%", width=50, text_color=TEXT_PRIMARY)
        self.thresh_lbl.pack(side="right")
        self.thresh_slider.configure(command=lambda v: self.thresh_lbl.configure(text=f"{v:.0f}%"))

        # Auto-clean toggle
        self.auto_var = ctk.BooleanVar(value=self.config.auto_clean_enabled)
        ctk.CTkCheckBox(card, text="Enable automatic cleanup (threshold)", variable=self.auto_var,
                       text_color=TEXT_PRIMARY, font=FONT_MEDIUM).pack(anchor="w", padx=15, pady=(0, 12))

        # Routine clean card
        routine_card = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=10)
        routine_card.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(routine_card, text="Routine Clean", font=FONT_MEDIUM, text_color=ACCENT).pack(anchor="w", padx=15, pady=(12, 4))

        self.routine_var = ctk.BooleanVar(value=self.config.routine_clean_enabled)
        ctk.CTkCheckBox(routine_card, text="Run smart clean on a schedule", variable=self.routine_var,
                       text_color=TEXT_PRIMARY, font=FONT_MEDIUM).pack(anchor="w", padx=15, pady=(0, 6))

        ctk.CTkLabel(routine_card, text="Interval (minutes)", font=FONT_MEDIUM, text_color=TEXT_SECONDARY).pack(anchor="w", padx=15, pady=(4, 2))
        interval_frame = ctk.CTkFrame(routine_card, fg_color="transparent")
        interval_frame.pack(fill="x", padx=15, pady=(0, 12))
        self.interval_slider = ctk.CTkSlider(interval_frame, from_=5, to=120, number_of_steps=23)
        self.interval_slider.set(self.config.routine_clean_interval_minutes)
        self.interval_slider.pack(side="left", fill="x", expand=True)
        self.interval_lbl = ctk.CTkLabel(interval_frame, text=f"{self.config.routine_clean_interval_minutes}m", width=45, text_color=TEXT_PRIMARY)
        self.interval_lbl.pack(side="right")
        self.interval_slider.configure(command=lambda v: self.interval_lbl.configure(text=f"{int(v)}m"))

        # Save button
        ctk.CTkButton(self, text="Save Settings", font=FONT_MEDIUM,
                     fg_color=ACCENT_GREEN, hover_color="#00cc77",
                     command=self._save).pack(pady=15)
        self.status_lbl = ctk.CTkLabel(self, text="", font=FONT_SMALL, text_color=ACCENT_GREEN)
        self.status_lbl.pack()

    def _save(self):
        self.config.api_key = self.api_entry.get().strip()
        self.config.theme = self.theme_var.get()
        self.config.auto_clean_threshold = self.thresh_slider.get()
        self.config.auto_clean_enabled = self.auto_var.get()
        self.config.routine_clean_enabled = self.routine_var.get()
        self.config.routine_clean_interval_minutes = int(self.interval_slider.get())
        self.config.save(Path(__file__).parent.parent / "config.json")
        ctk.set_appearance_mode(self.config.theme)
        self._apply_routine_to_app()
        self.status_lbl.configure(text="Settings saved!")
        self.after(2000, lambda: self.status_lbl.configure(text=""))

    def _apply_routine_to_app(self):
        app = self.winfo_toplevel()
        if not hasattr(app, '_routine_timer'):
            return
        if app._routine_timer is not None:
            app.after_cancel(app._routine_timer)
            app._routine_timer = None
        if self.config.routine_clean_enabled:
            app._schedule_routine_clean()
