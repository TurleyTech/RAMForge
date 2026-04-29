from collections import defaultdict, deque
from dataclasses import dataclass
import time

@dataclass
class LeakSuspect:
    pid: int
    name: str
    growth_rate_mb_per_min: float
    duration_minutes: float
    current_rss_mb: float
    confidence: float

class LeakDetector:
    def __init__(self, window_minutes: int = 10, growth_threshold_mb: float = 30.0):
        self.window = window_minutes * 60
        self.threshold = growth_threshold_mb
        self._history: dict = defaultdict(lambda: deque(maxlen=600))
        self._names: dict = {}

    def update(self, processes: list[dict]):
        now = time.time()
        for p in processes:
            self._history[p['pid']].append((now, p['rss']))
            self._names[p['pid']] = p['name']

    def get_suspects(self) -> list[LeakSuspect]:
        suspects = []
        now = time.time()
        for pid, samples in self._history.items():
            if len(samples) < 30:
                continue
            window_samples = [(t, r) for t, r in samples if now - t <= self.window]
            if len(window_samples) < 20:
                continue
            duration = window_samples[-1][0] - window_samples[0][0]
            if duration < 60:
                continue
            growth_mb = (window_samples[-1][1] - window_samples[0][1]) / (1024**2)
            growth_rate = growth_mb / (duration / 60)
            if growth_rate > 0.5:
                increases = sum(1 for i in range(1, len(window_samples))
                               if window_samples[i][1] > window_samples[i-1][1])
                confidence = increases / (len(window_samples) - 1)
                if confidence > 0.65:
                    suspects.append(LeakSuspect(
                        pid=pid,
                        name=self._names.get(pid, 'Unknown'),
                        growth_rate_mb_per_min=growth_rate,
                        duration_minutes=duration / 60,
                        current_rss_mb=window_samples[-1][1] / (1024**2),
                        confidence=confidence,
                    ))
        return sorted(suspects, key=lambda x: x.growth_rate_mb_per_min, reverse=True)
