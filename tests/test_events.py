"""Tests for the UPnP event bridge."""

from __future__ import annotations

from unittest.mock import MagicMock, patch, call

from sonotui.core.events import EventBridge, SpeakerStateChanged


def test_subscribe_all(mock_soco_device):
    app = MagicMock()
    bridge = EventBridge(app)

    devices = {mock_soco_device.uid: mock_soco_device}
    bridge.subscribe_all(devices)

    mock_soco_device.avTransport.subscribe.assert_called_once_with(auto_renew=True)
    mock_soco_device.renderingControl.subscribe.assert_called_once_with(auto_renew=True)


def test_unsubscribe_all(mock_soco_device):
    app = MagicMock()
    bridge = EventBridge(app)

    # Set up mock subscriptions
    av_sub = MagicMock()
    rc_sub = MagicMock()
    mock_soco_device.avTransport.subscribe.return_value = av_sub
    mock_soco_device.renderingControl.subscribe.return_value = rc_sub

    devices = {mock_soco_device.uid: mock_soco_device}
    bridge.subscribe_all(devices)
    bridge.unsubscribe_all()

    av_sub.unsubscribe.assert_called_once()
    rc_sub.unsubscribe.assert_called_once()


def test_callback_posts_message(mock_soco_device):
    app = MagicMock()
    bridge = EventBridge(app)

    av_sub = MagicMock()
    rc_sub = MagicMock()
    mock_soco_device.avTransport.subscribe.return_value = av_sub
    mock_soco_device.renderingControl.subscribe.return_value = rc_sub

    devices = {mock_soco_device.uid: mock_soco_device}
    bridge.subscribe_all(devices)

    # Get the callback that was set on the subscription
    callback = av_sub.callback
    assert callback is not None

    # Simulate a UPnP event
    event = MagicMock()
    event.variables = {"transport_state": "PLAYING"}
    callback(event)

    # Verify the app received a message
    app.call_from_thread.assert_called()
    args = app.call_from_thread.call_args
    assert args[0][0] == app.post_message
    msg = args[0][1]
    assert isinstance(msg, SpeakerStateChanged)
    assert msg.uid == mock_soco_device.uid
    assert msg.event_type == "transport"
