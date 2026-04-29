import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import customtkinter as ctk

class MemoryChart(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.fig = Figure(figsize=(7, 2.5), dpi=90, facecolor='#1a1a2e')
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#16213e')
        self.ax.tick_params(colors='#a0a0b0', labelsize=9)
        self.ax.set_ylabel('RAM %', color='#a0a0b0', fontsize=9)
        self.ax.set_ylim(0, 100)
        self.ax.spines['bottom'].set_color('#333355')
        self.ax.spines['left'].set_color('#333355')
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.axhline(y=80, color='#ffa502', linestyle='--', linewidth=0.8, alpha=0.5)
        self.ax.axhline(y=90, color='#ff4757', linestyle='--', linewidth=0.8, alpha=0.5)
        self.line, = self.ax.plot([], [], color='#00d4ff', linewidth=2)
        self._fill = None
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self._y = []

    def update_data(self, percentages: list):
        self._y = percentages[-180:]
        x = range(len(self._y))
        self.line.set_data(x, self._y)
        self.ax.set_xlim(0, max(len(self._y), 60))
        if self._fill:
            self._fill.remove()
        if self._y:
            self._fill = self.ax.fill_between(x, self._y, alpha=0.15, color='#00d4ff')
        self.canvas.draw_idle()
