
"""
IGRS - ConferenceControl 2.0
Gestão centralizada de KPIs e sincronização com o estado do Kamailio.
"""

import os
import json
import threading
from storage import NonPersistentStorage, PersistentStorage

KAMAILIO_STATE_FILE = os.getenv("KAMAILIO_STATE_FILE", "/tmp/conference_control_rooms.json")
PERSISTENT_METRICS_FILE = os.getenv("PERSISTENT_METRICS_FILE", "data/metrics.json")


class MetricsManager:
    """
    Coordena os KPIs do serviço ConferenceControl 2.0:
    1. completed_conferences: conferências terminadas com sucesso.
    2. failed_conference_attempts: falhas técnicas/rede/indisponibilidade (ex.: 480, 404 sala, 5xx).
       (Rejeições funcionais como 403 domínio não autorizado ou '*' pelo líder NÃO contam como falha técnica.)
    """

    def __init__(
        self,
        persistent_path: str = PERSISTENT_METRICS_FILE,
        kamailio_state_path: str = KAMAILIO_STATE_FILE,
    ):
        self._lock = threading.Lock()
        self.memory = NonPersistentStorage()
        self.persistent = PersistentStorage(persistent_path)
        self.kamailio_state_path = kamailio_state_path

        self._last_kamailio_counters = {
            "completed_conferences": 0,
            "failed_conference_attempts": 0,
        }
        self._baseline_initialized = False

    def record_completed_conference(self, count: int = 1) -> None:
        if count <= 0:
            return
        self.memory.increment("completed_conferences", count)
        self.persistent.increment("completed_conferences", count)

    def record_failed_attempt(self, count: int = 1) -> None:
        if count <= 0:
            return
        self.memory.increment("failed_conference_attempts", count)
        self.persistent.increment("failed_conference_attempts", count)

    def sync_from_kamailio_state(self) -> dict:
        """
        Lê o ficheiro de estado partilhado do Kamailio (/tmp/conference_control_rooms.json),
        calcula novos incrementos desde a última leitura e propaga para memória e disco.
        """
        room_summary = {
            "common": {
                "uri": "sip:common@acme.operator",
                "open": True,
                "participant-count": 0,
            },
            "team": {
                "uri": "sip:team@acme.operator",
                "open": False,
                "participant-count": 0,
                "pending-requests": 0,
            },
        }

        if not os.path.exists(self.kamailio_state_path):
            return room_summary

        try:
            with open(self.kamailio_state_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (OSError, json.JSONDecodeError):
            return room_summary

        common = raw.get("common", {})
        team = raw.get("team", {})
        room_summary["common"]["open"] = bool(common.get("open", True))
        room_summary["common"]["participant-count"] = len(common.get("participants", []))
        room_summary["team"]["open"] = bool(team.get("open", False))
        room_summary["team"]["participant-count"] = len(team.get("participants", []))
        room_summary["team"]["pending-requests"] = len(team.get("pending", {}))

        k_metrics = raw.get("metrics", {})
        cur_completed = int(k_metrics.get("completed_conferences", 0))
        cur_failed = int(k_metrics.get("failed_conference_attempts", 0))

        with self._lock:
            if not self._baseline_initialized:
                self._last_kamailio_counters["completed_conferences"] = cur_completed
                self._last_kamailio_counters["failed_conference_attempts"] = cur_failed
                self._baseline_initialized = True
                if cur_completed > 0:
                    self.record_completed_conference(cur_completed)
                if cur_failed > 0:
                    self.record_failed_attempt(cur_failed)
                return room_summary

            if cur_completed < self._last_kamailio_counters["completed_conferences"]:
                delta_completed = cur_completed
            else:
                delta_completed = cur_completed - self._last_kamailio_counters["completed_conferences"]

            if cur_failed < self._last_kamailio_counters["failed_conference_attempts"]:
                delta_failed = cur_failed
            else:
                delta_failed = cur_failed - self._last_kamailio_counters["failed_conference_attempts"]

            self._last_kamailio_counters["completed_conferences"] = cur_completed
            self._last_kamailio_counters["failed_conference_attempts"] = cur_failed

        if delta_completed > 0:
            self.record_completed_conference(delta_completed)
        if delta_failed > 0:
            self.record_failed_attempt(delta_failed)

        return room_summary

    def get_snapshot(self) -> dict:
        """Devolve a árvore completa alinhada com yang/conference-control.yang."""
        rooms = self.sync_from_kamailio_state()
        pers = self.persistent.read()
        mem = self.memory.read()

        return {
            "conference-control": {
                "metrics": {
                    "persistent": {
                        "completed-conferences": pers["completed_conferences"],
                        "failed-conference-attempts": pers["failed_conference_attempts"],
                        "last-updated": pers["last_updated"],
                    },
                    "non-persistent": {
                        "completed-conferences": mem["completed_conferences"],
                        "failed-conference-attempts": mem["failed_conference_attempts"],
                        "uptime-seconds": mem["uptime_seconds"],
                    },
                },
                "rooms": rooms,
            }
        }
