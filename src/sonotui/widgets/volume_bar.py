"""Volume bar display widget (used inline in speaker list)."""

from __future__ import annotations

from textual.widget import Widget
from textual.widgets import Label
from textual.app import ComposeResult


class VolumeBar(Widget):
    """Simple volume bar display."""

    def __init__(self, name: str, volume: int, muted: bool = False, **kwargs) -> None:
        super().__init__(**kwargs)
        self._speaker_name = name
        self._volume = volume
        self._muted = muted

    def compose(self) -> ComposeResult:
        bar_width = 10
        filled = int(self._volume / 100 * bar_width)
        bar = "=" * filled + "-" * (bar_width - filled)
        mute_str = " M" if self._muted else ""
        yield Label(f"{self._speaker_name[:12]:12s} [{bar}] {self._volume}%{mute_str}")
