"""Spotify URI input modal."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.message import Message
from textual.screen import ModalScreen
from textual.widgets import Input, Label


class SpotifyUriSubmitted(Message):
    """Posted when a Spotify URI is submitted."""

    def __init__(self, uri: str) -> None:
        self.uri = uri
        super().__init__()


class AddUriModal(ModalScreen):
    """Modal for entering a Spotify URI or share link."""

    BINDINGS = [
        Binding("escape", "dismiss", "Cancel"),
    ]

    DEFAULT_CSS = """
    AddUriModal {
        align: center middle;
    }

    #uri-dialog {
        width: 60;
        height: auto;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }
    """

    def compose(self) -> ComposeResult:
        with Vertical(id="uri-dialog"):
            yield Label("Add Spotify to Queue")
            yield Label("")
            yield Label("Paste a Spotify URI or share link:")
            yield Label("  e.g. spotify:track:4iV5W9uYEdYUVa79Axb7Rh")
            yield Label("  e.g. https://open.spotify.com/track/...")
            yield Label("")
            yield Input(placeholder="Spotify URI or URL", id="uri-input")

    def on_input_submitted(self, event: Input.Submitted) -> None:
        uri = event.value.strip()
        if uri:
            self.dismiss(SpotifyUriSubmitted(uri))
        else:
            self.notify("Please enter a Spotify URI", severity="warning")
