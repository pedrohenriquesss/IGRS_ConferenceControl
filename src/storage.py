"""
IGRS - ConferenceControl 2.0
Camada de armazenamento de métricas:
- NonPersistentStorage: mantém contadores apenas em RAM (reinicia a 0).
- PersistentStorage: guarda contadores em JSON no disco e recupera após reinício.
"""

import os
import json
import time
import threading
from datetime import datetime, timezone

DEFAULT_METRICS = {
    "completed_conferences": 0,
    "failed_conference_attempts": 0,
}

class NonPersistentStorage:
    """Armazenamento volátil em memória (perdido ao reiniciar o processo)."""

    def __init__(self):
        self._lock = threading.Lock()
        self._started_at = time.time()
        self._data = dict(DEFAULT_METRICS)

    def read(self) -> dict:
        with self._lock:
            result = dict(self._data)
            result["uptime_seconds"] = int(time.time() - self._started_at)
            return result

    def increment(self, metric_name: str, delta: int = 1) -> int:
        if metric_name not in DEFAULT_METRICS:
            raise ValueError(f"Métrica desconhecida: {metric_name}")
        with self._lock:
            self._data[metric_name] = int(self._data.get(metric_name, 0)) + delta
            return self._data[metric_name]

    def reset(self) -> None:
        with self._lock:
            self._started_at = time.time()
            self._data = dict(DEFAULT_METRICS)


class PersistentStorage:
    """Armazenamento persistente em ficheiro JSON (recuperado após reinício)."""

    def __init__(self, filepath: str = "data/metrics.json"):
        self.filepath = filepath
        self._lock = threading.RLock()
        self._ensure_file()

    def _ensure_file(self) -> None:
        parent = os.path.dirname(os.path.abspath(self.filepath))
        if parent and not os.path.exists(parent):
            os.makedirs(parent, exist_ok=True)

        if not os.path.exists(self.filepath):
            initial = dict(DEFAULT_METRICS)
            initial["last_updated"] = datetime.now(timezone.utc).isoformat()
            self._write_atomic(initial)

    def _write_atomic(self, payload: dict) -> None:
        tmp_path = f"{self.filepath}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, self.filepath)

    def read(self) -> dict:
        with self._lock:
            self._ensure_file()
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    raw = json.load(f)
            except (json.JSONDecodeError, OSError):
                raw = dict(DEFAULT_METRICS)

            return {
                "completed_conferences": int(raw.get("completed_conferences", 0)),
                "failed_conference_attempts": int(raw.get("failed_conference_attempts", 0)),
                "last_updated": raw.get("last_updated", datetime.now(timezone.utc).isoformat()),
            }

    def increment(self, metric_name: str, delta: int = 1) -> int:
        if metric_name not in DEFAULT_METRICS:
            raise ValueError(f"Métrica desconhecida: {metric_name}")
        with self._lock:
            current = self.read()
            current[metric_name] = int(current.get(metric_name, 0)) + delta
            current["last_updated"] = datetime.now(timezone.utc).isoformat()
            self._write_atomic(current)
            return current[metric_name]