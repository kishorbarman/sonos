"""Facade over SoCo device commands.

All methods are synchronous and must be called from Textual thread workers.
"""

from __future__ import annotations

import logging
from typing import Dict, List, Optional

import soco
from soco.exceptions import SoCoException

from sonotui.core.speaker import QueueItem

log = logging.getLogger(__name__)


class SonosController:
    """Command layer wrapping SoCo device operations."""

    def __init__(self, devices: Dict[str, soco.SoCo]):
        self._devices = devices

    def update_devices(self, devices: Dict[str, soco.SoCo]) -> None:
        self._devices = devices

    def _get(self, uid: str) -> soco.SoCo:
        device = self._devices.get(uid)
        if device is None:
            raise SoCoException(f"Speaker {uid} not found")
        return device

    def _get_coordinator(self, uid: str) -> soco.SoCo:
        """Get the group coordinator for a speaker (playback targets the coordinator)."""
        device = self._get(uid)
        group = device.group
        if group and group.coordinator:
            return group.coordinator
        return device

    def play(self, uid: str) -> None:
        self._get_coordinator(uid).play()

    def pause(self, uid: str) -> None:
        self._get_coordinator(uid).pause()

    def toggle_play(self, uid: str) -> None:
        coord = self._get_coordinator(uid)
        info = coord.get_current_transport_info()
        state = info.get("current_transport_state", "STOPPED")
        if state == "PLAYING":
            coord.pause()
        else:
            coord.play()

    def next_track(self, uid: str) -> None:
        self._get_coordinator(uid).next()

    def previous_track(self, uid: str) -> None:
        self._get_coordinator(uid).previous()

    def set_volume(self, uid: str, level: int) -> None:
        level = max(0, min(100, level))
        self._get(uid).volume = level

    def adjust_volume(self, uid: str, delta: int) -> int:
        device = self._get(uid)
        new_level = max(0, min(100, device.volume + delta))
        device.volume = new_level
        return new_level

    def set_mute(self, uid: str, muted: bool) -> None:
        self._get(uid).mute = muted

    def toggle_mute(self, uid: str) -> bool:
        device = self._get(uid)
        new_mute = not device.mute
        device.mute = new_mute
        return new_mute

    def join(self, uid: str, coordinator_uid: str) -> None:
        """Join a speaker to another speaker's group."""
        device = self._get(uid)
        coordinator = self._get(coordinator_uid)
        device.join(coordinator)

    def unjoin(self, uid: str) -> None:
        """Remove a speaker from its group."""
        self._get(uid).unjoin()

    def get_queue(self, uid: str, max_items: int = 100) -> List[QueueItem]:
        coord = self._get_coordinator(uid)
        raw_queue = coord.get_queue(max_items=max_items)
        items = []
        for i, item in enumerate(raw_queue):
            duration = 0
            if hasattr(item, "resources") and item.resources:
                dur_str = getattr(item.resources[0], "duration", None)
                if dur_str:
                    from sonotui.core.discovery import _parse_time
                    duration = _parse_time(dur_str)
            items.append(QueueItem(
                position=i + 1,
                title=getattr(item, "title", "Unknown"),
                artist=getattr(item, "creator", ""),
                album=getattr(item, "album", ""),
                duration=duration,
                uri=getattr(item, "resources", [{}])[0].uri if hasattr(item, "resources") and item.resources else "",
            ))
        return items

    def clear_queue(self, uid: str) -> None:
        self._get_coordinator(uid).clear_queue()

    def seek(self, uid: str, seconds: int) -> None:
        hours, remainder = divmod(max(0, seconds), 3600)
        minutes, secs = divmod(remainder, 60)
        self._get_coordinator(uid).seek(f"{hours}:{minutes:02d}:{secs:02d}")
