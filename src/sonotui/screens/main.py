"""Main screen composing all panels."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Header, Footer

from sonotui.widgets.speaker_list import SpeakerList
from sonotui.widgets.now_playing import NowPlaying
from sonotui.widgets.queue_view import QueueView


class MainScreen(Screen):
    """Primary screen with sidebar and main content panels."""

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            yield SpeakerList(id="sidebar")
            with Vertical(id="main-content"):
                yield NowPlaying(id="now-playing")
                yield QueueView(id="queue-view")
        yield Footer()
