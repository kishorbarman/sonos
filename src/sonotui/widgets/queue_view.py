"""Queue view widget."""

from __future__ import annotations

from typing import List, Optional

from textual.app import ComposeResult
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Label

from sonotui.core.speaker import QueueItem, format_seconds


class QueueView(Widget):
    """Displays the current playback queue."""

    queue: reactive[list] = reactive(list, recompose=True)
    current_track_uri: reactive[str] = reactive("")

    def compose(self) -> ComposeResult:
        yield Label("QUEUE", classes="section-header")

        items: List[QueueItem] = self.queue
        if not items:
            yield Label("  Queue is empty", classes="muted")
            return

        for item in items:
            duration = format_seconds(item.duration) if item.duration else ""
            playing = " <-- playing" if item.uri and item.uri == self.current_track_uri else ""
            artist_part = f" - {item.artist}" if item.artist else ""
            dur_part = f"  ({duration})" if duration else ""
            yield Label(
                f"  {item.position}. {item.title}{artist_part}{dur_part}{playing}",
                classes="queue-item",
            )
