import psutil
from core.win_api import purge_standby_list, empty_working_sets_system, empty_process_working_set, enable_se_debug_privilege
from utils.admin import is_admin
from utils.logger import get_logger

log = get_logger(__name__)

class MemoryCleaner:
    def __init__(self):
        self._admin = is_admin()
        if self._admin:
            try:
                enable_se_debug_privilege()
            except Exception as e:
                log.warning(f"Could not enable SeDebugPrivilege: {e}")

    def smart_clean(self) -> dict:
        before = psutil.virtual_memory()
        results = {
            'working_sets_trimmed': self.trim_all_working_sets(),
            'standby_cleared': self.clear_standby_list(),
            'before_available_mb': before.available / (1024**2),
        }
        after = psutil.virtual_memory()
        results['after_available_mb'] = after.available / (1024**2)
        results['freed_mb'] = max(0, results['after_available_mb'] - results['before_available_mb'])
        return results

    def trim_all_working_sets(self) -> bool:
        if not self._admin:
            return self._trim_user_processes()
        try:
            empty_working_sets_system()
            log.info("System-wide working set trim completed")
            return True
        except Exception as e:
            log.error(f"System working set trim failed: {e}")
            return self._trim_user_processes()

    def _trim_user_processes(self) -> bool:
        import psutil
        count = 0
        for p in psutil.process_iter(['pid']):
            try:
                if empty_process_working_set(p.info['pid']):
                    count += 1
            except Exception:
                continue
        log.info(f"Trimmed {count} user processes")
        return count > 0

    def clear_standby_list(self) -> bool:
        if not self._admin:
            log.warning("Admin required for standby list clearing")
            return False
        try:
            purge_standby_list()
            log.info("Standby list cleared")
            return True
        except Exception as e:
            log.error(f"Standby list clear failed: {e}")
            return False

    def trim_process(self, pid: int) -> bool:
        return empty_process_working_set(pid)
