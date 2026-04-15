"""Sonos speaker discovery via SoCo."""

from __future__ import annotations

import logging
from typing import Dict, Optional

import soco

from sonotui.core.speaker import SpeakerState

log = logging.getLogger(__name__)


def discover_speakers(timeout: int = 5) -> Dict[str, soco.SoCo]:
    """Discover Sonos speakers on the local network.

    Returns a dict mapping speaker UID to SoCo device instance.
    """
    devices = soco.discover(timeout=timeout)
    if not devices:
        return {}
    return {device.uid: device for device in devices}


def build_speaker_state(device: soco.SoCo) -> SpeakerState:
    """Build a SpeakerState from a SoCo device, fetching current info."""
    try:
        track_info = device.get_current_track_info()
        transport_info = device.get_current_transport_info()
    except Exception:
        log.warning("Failed to get info from %s", device.player_name)
        track_info = {}
        transport_info = {}

    group = device.group
    is_coordinator = group is not None and group.coordinator.uid == device.uid
    group_members = [m.uid for m in group.members] if group else [device.uid]
    group_id = group.uid if group else device.uid

    duration = _parse_time(track_info.get("duration", "0:00:00"))
    position = _parse_time(track_info.get("position", "0:00:00"))

    return SpeakerState(
        uid=device.uid,
        name=device.player_name,
        ip=device.ip_address,
        is_coordinator=is_coordinator,
        group_id=group_id,
        group_members=group_members,
        transport_state=transport_info.get(
            "current_transport_state", "STOPPED"
        ),
        track_title=track_info.get("title", ""),
        track_artist=track_info.get("artist", ""),
        track_album=track_info.get("album", ""),
        track_uri=track_info.get("uri", ""),
        track_duration=duration,
        track_position=position,
        album_art_uri=track_info.get("album_art", ""),
        volume=device.volume,
        muted=device.mute,
        queue_size=device.queue_size,
        online=True,
    )


def _parse_time(time_str: str) -> int:
    """Parse 'H:MM:SS' or 'M:SS' into total seconds."""
    try:
        parts = time_str.split(":")
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
        elif len(parts) == 2:
            return int(parts[0]) * 60 + int(parts[1])
        return 0
    except (ValueError, AttributeError):
        return 0
