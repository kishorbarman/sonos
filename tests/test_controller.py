"""Tests for the SonosController facade."""

from __future__ import annotations

import pytest
from unittest.mock import MagicMock

from soco.exceptions import SoCoException

from sonotui.core.controller import SonosController


@pytest.fixture
def controller(mock_soco_device, mock_soco_device_2):
    devices = {
        mock_soco_device.uid: mock_soco_device,
        mock_soco_device_2.uid: mock_soco_device_2,
    }
    return SonosController(devices)


def test_play(controller, mock_soco_device):
    controller.play(mock_soco_device.uid)
    mock_soco_device.play.assert_called_once()


def test_pause(controller, mock_soco_device):
    controller.pause(mock_soco_device.uid)
    mock_soco_device.pause.assert_called_once()


def test_toggle_play_when_playing(controller, mock_soco_device):
    controller.toggle_play(mock_soco_device.uid)
    mock_soco_device.pause.assert_called_once()


def test_toggle_play_when_stopped(controller, mock_soco_device_2):
    controller.toggle_play(mock_soco_device_2.uid)
    mock_soco_device_2.play.assert_called_once()


def test_next_track(controller, mock_soco_device):
    controller.next_track(mock_soco_device.uid)
    mock_soco_device.next.assert_called_once()


def test_previous_track(controller, mock_soco_device):
    controller.previous_track(mock_soco_device.uid)
    mock_soco_device.previous.assert_called_once()


def test_set_volume(controller, mock_soco_device):
    controller.set_volume(mock_soco_device.uid, 75)
    assert mock_soco_device.volume == 75


def test_set_volume_clamps(controller, mock_soco_device):
    controller.set_volume(mock_soco_device.uid, 150)
    assert mock_soco_device.volume == 100

    controller.set_volume(mock_soco_device.uid, -10)
    assert mock_soco_device.volume == 0


def test_adjust_volume(controller, mock_soco_device):
    mock_soco_device.volume = 50
    result = controller.adjust_volume(mock_soco_device.uid, 5)
    assert result == 55


def test_toggle_mute(controller, mock_soco_device):
    mock_soco_device.mute = False
    result = controller.toggle_mute(mock_soco_device.uid)
    assert result is True
    assert mock_soco_device.mute is True


def test_join(controller, mock_soco_device, mock_soco_device_2):
    controller.join(mock_soco_device_2.uid, mock_soco_device.uid)
    mock_soco_device_2.join.assert_called_once_with(mock_soco_device)


def test_unjoin(controller, mock_soco_device_2):
    controller.unjoin(mock_soco_device_2.uid)
    mock_soco_device_2.unjoin.assert_called_once()


def test_clear_queue(controller, mock_soco_device):
    controller.clear_queue(mock_soco_device.uid)
    mock_soco_device.clear_queue.assert_called_once()


def test_unknown_speaker_raises(controller):
    with pytest.raises(SoCoException):
        controller.play("UNKNOWN_UID")
