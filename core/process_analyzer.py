import psutil
from utils.logger import get_logger

log = get_logger(__name__)

class ProcessAnalyzer:
    CRITICAL_PROCESSES = {
        'csrss.exe', 'lsass.exe', 'smss.exe', 'wininit.exe',
        'services.exe', 'winlogon.exe', 'system', 'system idle process',
        'registry', 'memory compression', 'secure system',
    }

    def is_critical(self, name: str) -> bool:
        return name.lower() in self.CRITICAL_PROCESSES

    def get_process_details(self, pid: int) -> dict | None:
        try:
            p = psutil.Process(pid)
            with p.oneshot():
                mi = p.memory_info()
                return {
                    'pid': pid,
                    'name': p.name(),
                    'exe': p.exe() if not self.is_critical(p.name()) else 'N/A',
                    'status': p.status(),
                    'rss_mb': mi.rss / (1024**2),
                    'vms_mb': mi.vms / (1024**2),
                    'percent': p.memory_percent(),
                    'num_threads': p.num_threads(),
                    'create_time': p.create_time(),
                    'is_critical': self.is_critical(p.name()),
                }
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None

    def format_process_table(self, processes: list[dict], top_n: int = 15) -> str:
        lines = [f"{'PID':<8} {'Name':<30} {'RSS (MB)':<12} {'%':<8}"]
        lines.append('-' * 60)
        for p in processes[:top_n]:
            lines.append(f"{p['pid']:<8} {p['name'][:29]:<30} {p['rss']/(1024**2):<12.1f} {p['percent']:<8.2f}")
        return '\n'.join(lines)
