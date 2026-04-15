"""Help screen overlay."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Label, Static

HELP_TEXT = """\
 KEYBOARD SHORTCUTS

 Playback
   Space      Play / Pause
   n          Next track
   p          Previous track

 Volume
   + / =      Volume up
   -          Volume down
   m          Mute / unmute

 Navigation
   Up/Down    Navigate lists
   Tab        Cycle panels
   1-9        Select speaker by index

 Speakers
   g          Group speaker (opens picker)
   u          Ungroup speaker

 Queue
   a          Add Spotify URI
   c          Clear queue

 App
   ?          This help screen
   q          Quit

 Press Escape or ? to close
"""


class HelpScreen(ModalScreen):
    """Modal help screen showing keyboard shortcuts."""

    BINDINGS = [
        Binding("escape", "dismiss", "Close"),
        Binding("question_mark", "dismiss", "Close"),
    ]

    DEFAULT_CSS = """
    HelpScreen {
        align: center middle;
    }

    #help-dialog {
        width: 50;
        height: auto;
        max-height: 80%;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }
    """

    def compose(self) -> ComposeResult:
        with Vertical(id="help-dialog"):
            yield Static(HELP_TEXT)
