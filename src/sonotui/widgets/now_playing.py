"""Now Playing panel widget."""

from __future__ import annotations

from typing import Optional

from textual.app import ComposeResult
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Label, ProgressBar, Static

from sonotui.core.speaker import SpeakerState, format_seconds


class NowPlaying(Widget):
    """Displays current track info, progress bar, and volume for the selected speaker."""

    speaker: reactive[Optional[SpeakerState]] = reactive(None, recompose=True)

    def compose(self) -> ComposeResult:
        yield Label("NOW PLAYING", classes="section-header")

        state = self.speaker
        if state is None:
            yield Label("Select a speaker", classes="muted")
            return

        if not state.online:
            yield Label(f"{state.name} is offline", classes="muted")
            return

        if not state.track_title and state.transport_state == "STOPPED":
            yield Label("Nothing playing", classes="muted")
            return

        yield Label(f"  Track:  {state.track_title or 'Unknown'}", id="track-title")
        yield Label(f"  Artist: {state.track_artist or 'Unknown'}", id="track-artist")
        yield Label(f"  Album:  {state.track_album or 'Unknown'}", id="track-album")
        yield Static("")

        # Progress bar
        elapsed = format_seconds(state.track_position)
        total = format_seconds(state.track_duration)
        bar_width = 30
        if state.track_duration > 0:
            filled = int(state.progress_fraction * bar_width)
        else:
            filled = 0
        bar = "=" * filled + ">" + "-" * (bar_width - filled)
        yield Label(f"  [{bar}] {elapsed} / {total}", id="track-progress")

        # Volume
        vol_bar_width = 15
        vol_filled = int(state.volume / 100 * vol_bar_width)
        vol_bar = "=" * vol_filled + "-" * (vol_bar_width - vol_filled)
        mute_str = " (MUTED)" if state.muted else ""
        yield Label(f"  Vol: [{vol_bar}] {state.volume}%{mute_str}", id="track-volume")

    def on_mount(self) -> None:
        self._timer = self.set_interval(1.0, self._tick_progress)

    def _tick_progress(self) -> None:
        state = self.speaker
        if state is None:
            return
        if state.is_playing and state.track_duration > 0:
            state.track_position = min(state.track_position + 1, state.track_duration)
            self.mutate_reactive(NowPlaying.speaker)
