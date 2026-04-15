"""Speaker state model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class SpeakerState:
    """Single source of truth for a Sonos speaker's current state."""

    uid: str
    name: str
    ip: str
    is_coordinator: bool = False
    group_id: str = ""
    group_members: List[str] = field(default_factory=list)
    transport_state: str = "STOPPED"  # PLAYING, PAUSED_PLAYBACK, STOPPED, TRANSITIONING
    track_title: str = ""
    track_artist: str = ""
    track_album: str = ""
    track_uri: str = ""
    track_duration: int = 0
    track_position: int = 0
    album_art_uri: str = ""
    volume: int = 0
    muted: bool = False
    queue_size: int = 0
    online: bool = True

    @property
    def is_playing(self) -> bool:
        return self.transport_state == "PLAYING"

    @property
    def is_paused(self) -> bool:
        return self.transport_state == "PAUSED_PLAYBACK"

    @property
    def display_status(self) -> str:
        status_map = {
            "PLAYING": "Playing",
            "PAUSED_PLAYBACK": "Paused",
            "STOPPED": "Stopped",
            "TRANSITIONING": "...",
        }
        if not self.online:
            return "Offline"
        return status_map.get(self.transport_state, "Unknown")

    @property
    def progress_fraction(self) -> float:
        if self.track_duration <= 0:
            return 0.0
        return min(self.track_position / self.track_duration, 1.0)


def format_seconds(seconds: int) -> str:
    """Format seconds as M:SS."""
    minutes, secs = divmod(max(0, seconds), 60)
    return f"{minutes}:{secs:02d}"


@dataclass
class QueueItem:
    """A track in the Sonos queue."""

    position: int
    title: str
    artist: str
    album: str
    duration: int = 0
    uri: str = ""
