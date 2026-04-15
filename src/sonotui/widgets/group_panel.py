"""Group display panel (integrated into speaker list sidebar)."""

from __future__ import annotations

from typing import Dict

from textual.app import ComposeResult
from textual.widget import Widget
from textual.widgets import Label

from sonotui.core.speaker import SpeakerState


class GroupPanel(Widget):
    """Displays speaker groupings."""

    def __init__(self, speakers: Dict[str, SpeakerState], **kwargs) -> None:
        super().__init__(**kwargs)
        self._speakers = speakers

    def compose(self) -> ComposeResult:
        yield Label("GROUPS", classes="section-header")

        if not self._speakers:
            yield Label("  No speakers", classes="muted")
            return

        seen_groups = set()
        for uid, state in sorted(self._speakers.items(), key=lambda x: x[1].name):
            if not state.is_coordinator or state.group_id in seen_groups:
                continue
            seen_groups.add(state.group_id)

            members = [
                self._speakers[m_uid].name
                for m_uid in state.group_members
                if m_uid != uid and m_uid in self._speakers
            ]

            if members:
                yield Label(f"  {state.name} (c)", classes="group-coordinator")
                for name in members:
                    yield Label(f"    + {name}", classes="group-member")
            else:
                yield Label(f"  {state.name} (solo)")
