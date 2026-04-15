"""Shared test fixtures."""

from __future__ import annotations

from unittest.mock import MagicMock, PropertyMock
import pytest

import soco


def _make_soco_mock(uid, name, ip, volume, muted, queue_size, track_info, transport_info):
    """Helper to build a mock SoCo device without spec restrictions."""
    device = MagicMock()
    device.uid = uid
    device.player_name = name
    device.ip_address = ip
    device.volume = volume
    device.mute = muted
    device.queue_size = queue_size
    device.get_current_track_info.return_value = track_info
    device.get_current_transport_info.return_value = transport_info

    # UPnP service mocks for event subscriptions
    device.avTransport = MagicMock()
    device.renderingControl = MagicMock()

    # Group mock -- coordinator is itself by default
    group = MagicMock()
    group.uid = f"GROUP_{uid}"
    group.coordinator = device
    group.members = [device]
    device.group = group

    return device


@pytest.fixture
def mock_soco_device():
    """Create a mock SoCo device with realistic defaults."""
    return _make_soco_mock(
        uid="RINCON_TEST001",
        name="Living Room",
        ip="192.168.1.100",
        volume=50,
        muted=False,
        queue_size=3,
        track_info={
            "title": "Bohemian Rhapsody",
            "artist": "Queen",
            "album": "A Night at the Opera",
            "uri": "spotify:track:test123",
            "duration": "0:05:55",
            "position": "0:01:30",
            "album_art": "http://example.com/art.jpg",
        },
        transport_info={
            "current_transport_state": "PLAYING",
            "current_transport_status": "OK",
        },
    )


@pytest.fixture
def mock_soco_device_2():
    """Create a second mock SoCo device."""
    return _make_soco_mock(
        uid="RINCON_TEST002",
        name="Kitchen",
        ip="192.168.1.101",
        volume=65,
        muted=False,
        queue_size=0,
        track_info={
            "title": "",
            "artist": "",
            "album": "",
            "uri": "",
            "duration": "0:00:00",
            "position": "0:00:00",
            "album_art": "",
        },
        transport_info={
            "current_transport_state": "STOPPED",
        },
    )
