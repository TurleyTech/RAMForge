import customtkinter as ctk
import threading
from ai.claude_client import ClaudeClient
from ai.prompts import CHAT_TEMPLATE
from ai.process_advisor import ProcessAdvisor
from ui.theme import *

class AIChatFrame(ctk.CTkFrame):
    def __init__(self, parent, claude: ClaudeClient | None, monitor, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.claude = claude
        self.monitor = monitor
        self.conversation = []
        self.advisor = ProcessAdvisor(claude) if claude else None
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text="AI Memory Assistant", font=FONT_LARGE, text_color=ACCENT).pack(pady=(15, 5))

        if not self.claude:
            ctk.CTkLabel(self, text="Set your Claude API key in Settings to enable AI features",
                        font=FONT_MEDIUM, text_color=ACCENT_ORANGE).pack(pady=20)

        # Quick question buttons
        quick = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=8)
        quick.pack(fill="x", padx=15, pady=(0, 8))
        ctk.CTkLabel(quick, text="Quick questions:", font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(side="left", padx=10)
        for q in ["Why is my RAM full?", "What can I safely close?", "Any memory leaks?"]:
            ctk.CTkButton(quick, text=q, height=28, fg_color="#333355", hover_color=ACCENT,
                         command=lambda q=q: self._ask(q)).pack(side="left", padx=4, pady=6)

        # Chat display
        self.display = ctk.CTkTextbox(self, font=FONT_MONO, fg_color=CARD_BG,
                                       text_color=TEXT_PRIMARY, state="disabled", corner_radius=8)
        self.display.pack(fill="both", expand=True, padx=15, pady=(0, 8))

        # Input
        inp = ctk.CTkFrame(self, fg_color="transparent")
        inp.pack(fill="x", padx=15, pady=(0, 15))
        self.entry = ctk.CTkEntry(inp, placeholder_text="Ask about your memory usage...",
                                   font=FONT_MEDIUM, fg_color=CARD_BG)
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self._send())
        self.btn_send = ctk.CTkButton(inp, text="Ask AI", width=90,
                                       fg_color=ACCENT, hover_color="#00aacc",
                                       command=self._send)
        self.btn_send.pack(side="right")

        self._append("RAMForge AI", "Hello! I'm your AI memory assistant. Ask me anything about your system's RAM usage, or use the quick buttons above.")

    def _ask(self, question: str):
        self.entry.delete(0, "end")
        self.entry.insert(0, question)
        self._send()

    def _send(self):
        msg = self.entry.get().strip()
        if not msg or not self.claude:
            return
        self.entry.delete(0, "end")
        self._append("You", msg)
        self.btn_send.configure(state="disabled", text="...")

        def do_chat():
            snap = self.monitor.history[-1] if self.monitor.history else None
            top_procs = ", ".join(f"{p['name']}({p['rss']//(1024**2)}MB)" for p in (snap.processes[:5] if snap else []))
            ctx = CHAT_TEMPLATE.format(
                total_ram_gb=snap.total_gb if snap else 0,
                used_gb=snap.used_gb if snap else 0,
                used_percent=snap.percent_used if snap else 0,
                available_gb=snap.available_gb if snap else 0,
                top_processes=top_procs or "N/A",
                question=msg,
            )
            reply, self.conversation = self.claude.chat(self.conversation, ctx)
            self.after(0, lambda: self._append("RAMForge AI", reply))
            self.after(0, lambda: self.btn_send.configure(state="normal", text="Ask AI"))

        threading.Thread(target=do_chat, daemon=True).start()

    def _append(self, sender: str, msg: str):
        self.display.configure(state="normal")
        self.display.insert("end", f"\n{'─'*40}\n{sender}:\n{msg}\n")
        self.display.configure(state="disabled")
        self.display.see("end")
