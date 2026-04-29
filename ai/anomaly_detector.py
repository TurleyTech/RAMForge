from ai.claude_client import ClaudeClient
from ai.prompts import ANOMALY_TEMPLATE
from core.leak_detector import LeakSuspect

class AnomalyDetector:
    def __init__(self, claude: ClaudeClient):
        self.claude = claude

    def analyze_suspect(self, suspect: LeakSuspect, total_ram_gb: float, used_percent: float) -> str:
        prompt = ANOMALY_TEMPLATE.format(
            name=suspect.name,
            pid=suspect.pid,
            rss_mb=suspect.current_rss_mb,
            growth_rate=suspect.growth_rate_mb_per_min,
            duration=suspect.duration_minutes,
            confidence=suspect.confidence,
            total_ram_gb=total_ram_gb,
            used_percent=used_percent,
        )
        return self.claude.analyze(prompt)
