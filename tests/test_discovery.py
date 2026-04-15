"""Tests for speaker discovery and state building."""

from __future__ import annotations

from unittest.mock import patch, MagicMock

from sonotui.core.discovery import build_speaker_state, discover_speakers, _parse_time


def test_parse_time_hms():
    assert _parse_time("1:02:03") == 3723


def test_parse_time_ms():
    assert _parse_time("3:45") == 225


def test_parse_time_zero():
    assert _parse_time("0:00:00") == 0


def test_parse_time_invalid():
    assert _parse_time("invalid") == 0
    assert _parse_time("") == 0
    assert _parse_time(None) == 0


def test_build_speaker_state(mock_soco_device):
    state = build_speaker_state(mock_soco_device)
    assert state.uid == "RINCON_TEST001"
    assert state.name == "Living Room"
    assert state.ip == "192.168.1.100"
    assert state.is_coordinator is True
    assert state.transport_state == "PLAYING"
    assert state.track_title == "Bohemian Rhapsody"
    assert state.track_artist == "Queen"
    assert state.track_duration == 355  # 5:55
    assert state.track_position == 90  # 1:30
    assert state.volume == 50
    assert state.muted is False
    assert state.online is True


def test_build_speaker_state_failure(mock_soco_device):
    mock_soco_device.get_current_track_info.side_effect = Exception("timeout")
    state = build_speaker_state(mock_soco_device)
    assert state.uid == "RINCON_TEST001"
    assert state.track_title == ""
    assert state.transport_state == "STOPPED"


@patch("sonotui.core.discovery.soco.discover")
def test_discover_speakers_returns_devices(mock_discover):
    device = MagicMock()
    device.uid = "TEST_UID"
    mock_discover.return_value = {device}
    result = discover_speakers(timeout=2)
    assert "TEST_UID" in result
    assert result["TEST_UID"] is device


@patch("sonotui.core.discovery.soco.discover")
def test_discover_speakers_returns_empty(mock_discover):
    mock_discover.return_value = None
    result = discover_speakers()
    assert result == {}
