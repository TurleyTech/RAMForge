from collections import defaultdict, deque
import numpy as np

class LocalAnomalyDetector:
    def __init__(self, baseline_window: int = 100):
        self.baseline_window = baseline_window
        self._baselines: dict = defaultdict(lambda: deque(maxlen=baseline_window))

    def update(self, name: str, rss_mb: float):
        self._baselines[name].append(rss_mb)

    def is_anomalous(self, name: str, rss_mb: float) -> tuple:
        data = list(self._baselines[name])
        if len(data) < 20:
            return False, 0.0
        arr = np.array(data)
        z = (rss_mb - np.mean(arr)) / (np.std(arr) + 1e-6)
        return abs(z) > 3.0, float(z)

    def predict_minutes_to_threshold(self, history: list, threshold: float = 85.0, interval_s: float = 1.0) -> float | None:
        if len(history) < 10:
            return None
        arr = np.array(history[-60:])
        x = np.arange(len(arr))
        coeffs = np.polyfit(x, arr, 1)
        slope = coeffs[0]
        if slope <= 0:
            return None
        samples = (threshold - arr[-1]) / slope
        if samples <= 0:
            return 0.0
        return samples * interval_s / 60
