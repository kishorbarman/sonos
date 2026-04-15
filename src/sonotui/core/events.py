"""UPnP event subscription bridge to Textual messages."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import soco
from soco import events as soco_events

from textual.app import App
from textual.message import Message

log = logging.getLogger(__name__)


class SpeakerStateChanged(Message):
    """Posted when a speaker's state changes via UPnP event."""

    def __init__(self, uid: str, event_type: str, variables: Dict[str, Any]) -> None:
        self.uid = uid
        self.event_type = event_type  # "transport" or "rendering"
        self.variables = variables
        super().__init__()


class EventBridge:
    """Subscribes to SoCo UPnP events and forwards them as Textual messages."""

    def __init__(self, app: App):
        self._app = app
        self._subscriptions: List[soco_events.Subscription] = []

    def subscribe_all(self, devices: Dict[str, soco.SoCo]) -> None:
        """Subscribe to avTransport and renderingControl events for all devices."""
        self.unsubscribe_all()

        for uid, device in devices.items():
            try:
                av_sub = device.avTransport.subscribe(auto_renew=True)
                av_sub.callback = self._make_callback(uid, "transport")
                self._subscriptions.append(av_sub)
            except Exception:
                log.warning("Failed to subscribe to avTransport for %s", uid)

            try:
                rc_sub = device.renderingControl.subscribe(auto_renew=True)
                rc_sub.callback = self._make_callback(uid, "rendering")
                self._subscriptions.append(rc_sub)
            except Exception:
                log.warning("Failed to subscribe to renderingControl for %s", uid)

    def _make_callback(self, uid: str, event_type: str):
        """Create a callback that bridges SoCo events to Textual messages."""
        def callback(event):
            try:
                variables = dict(event.variables) if hasattr(event, "variables") else {}
                self._app.call_from_thread(
                    self._app.post_message,
                    SpeakerStateChanged(uid=uid, event_type=event_type, variables=variables),
                )
            except Exception:
                log.debug("Failed to post event for %s", uid, exc_info=True)
        return callback

    def unsubscribe_all(self) -> None:
        """Unsubscribe from all active event subscriptions."""
        for sub in self._subscriptions:
            try:
                sub.unsubscribe()
            except Exception:
                pass
        self._subscriptions.clear()
