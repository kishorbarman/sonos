"""Queue operations for Sonos speakers."""

from __future__ import annotations

from typing import List

from sonotui.core.controller import SonosController
from sonotui.core.speaker import QueueItem


class QueueManager:
    """Convenience wrapper for queue operations via the controller."""

    def __init__(self, controller: SonosController):
        self._controller = controller

    def get_queue(self, uid: str) -> List[QueueItem]:
        return self._controller.get_queue(uid)

    def clear(self, uid: str) -> None:
        self._controller.clear_queue(uid)
