import pystray
from PIL import Image, ImageDraw
import threading

class TrayIcon:
    def __init__(self, app):
        self.app = app
        self._icon = None
        self._thread = None
        self._create()

    def _make_icon(self) -> Image.Image:
        img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse([4, 4, 60, 60], fill='#00d4ff')
        draw.text((16, 18), "RF", fill='white')
        return img

    def _create(self):
        menu = pystray.Menu(
            pystray.MenuItem("Show RAMForge", self._show, default=True),
            pystray.MenuItem("Smart Clean", self._clean),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", self._exit),
        )
        self._icon = pystray.Icon("RAMForge", self._make_icon(), "RAMForge", menu)
        self._thread = threading.Thread(target=self._icon.run, daemon=True)
        self._thread.start()

    def _show(self, icon=None, item=None):
        self.app.after(0, self.app.deiconify)

    def _clean(self, icon=None, item=None):
        self.app.after(0, self.app._on_smart_clean)

    def _exit(self, icon=None, item=None):
        self._icon.stop()
        self.app.after(0, self.app.destroy)

    def notify(self, title: str, msg: str):
        if self._icon:
            self._icon.notify(msg, title)

    def stop(self):
        if self._icon:
            try:
                self._icon.stop()
            except Exception:
                pass
