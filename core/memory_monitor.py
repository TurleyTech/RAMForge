import psutil
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from core.win_api import get_global_memory_status

@dataclass
class MemorySnapshot:
    timestamp: float
    percent_used: float
    total_gb: float
    available_gb: float
    used_gb: float
    processes: list = field(default_factory=list)

class MemoryMonitor:
    def __init__(self, interval: float = 1.0, history_size: int = 300):
        self.interval = interval
        self.history: deque = deque(maxlen=history_size)
        self._running = False
        self._thread = None
        self._callbacks = []

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def on_update(self, cb):
        self._callbacks.append(cb)

    def _loop(self):
        while self._running:
            snap = self._snapshot()
            self.history.append(snap)
            for cb in self._callbacks:
                try:
                    cb(snap)
                except Exception:
                    pass
            time.sleep(self.interval)

    def _snapshot(self) -> MemorySnapshot:
        vm = psutil.virtual_memory()
        procs = []
        for p in psutil.process_iter(['pid', 'name', 'memory_info', 'memory_percent', 'status']):
            try:
                info = p.info
                mi = info['memory_info']
                procs.append({
                    'pid': info['pid'],
                    'name': info['name'] or 'Unknown',
                    'rss': mi.rss,
                    'vms': mi.vms,
                    'percent': round(info['memory_percent'], 2),
                    'status': info['status'],
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        procs.sort(key=lambda x: x['rss'], reverse=True)
        return MemorySnapshot(
            timestamp=time.time(),
            percent_used=vm.percent,
            total_gb=vm.total / (1024**3),
            available_gb=vm.available / (1024**3),
            used_gb=vm.used / (1024**3),
            processes=procs,
        )
