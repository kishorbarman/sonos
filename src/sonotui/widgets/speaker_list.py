"""Speaker list sidebar widget."""

from __future__ import annotations

from typing import Dict, Optional

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Label, ListItem, ListView

from sonotui.core.speaker import SpeakerState


class SpeakerSelected(Message):
    """Posted when a speaker is selected in the list."""

    def __init__(self, uid: str) -> None:
        self.uid = uid
        super().__init__()


class SpeakerList(Widget):
    """Sidebar widget showing all discovered speakers."""

    speakers: reactive[dict] = reactive(dict, recompose=True)
    selected_uid: reactive[str] = reactive("")

    def compose(self) -> ComposeResult:
        speakers: Dict[str, SpeakerState] = self.speakers
        if not speakers:
            yield Label("Searching for speakers...", classes="muted")
            return

        yield Label("SPEAKERS", classes="section-header")
        items = []
        for uid, state in sorted(speakers.items(), key=lambda x: x[1].name):
            prefix = "> " if uid == self.selected_uid else "  "
            coord = " *" if state.is_coordinator else ""
            status = state.display_status
            if not state.online:
                label = f"{prefix}{state.name} (offline)"
                items.append(ListItem(Label(label, classes="speaker-offline"), id=f"sp-{uid}"))
            else:
                label = f"{prefix}{state.name}{coord} [{status}]"
                items.append(ListItem(Label(label), id=f"sp-{uid}"))

        list_view = ListView(*items, id="speaker-listview")
        yield list_view

        # Group display
        yield Label("", classes="separator")
        yield Label("GROUPS", classes="section-header")
        groups = self._build_groups(speakers)
        for coord_name, members in groups.items():
            yield Label(f"  {coord_name} (c)", classes="group-coordinator")
            for member_name in members:
                yield Label(f"    + {member_name}", classes="group-member")

        # Volume display
        yield Label("", classes="separator")
        yield Label("VOLUME", classes="section-header")
        for uid, state in sorted(speakers.items(), key=lambda x: x[1].name):
            if not state.online:
                continue
            bar_width = 10
            filled = int(state.volume / 100 * bar_width)
            bar = "=" * filled + "-" * (bar_width - filled)
            mute_indicator = " M" if state.muted else ""
            yield Label(f"  {state.name[:12]:12s} [{bar}] {state.volume}%{mute_indicator}")

    def _build_groups(self, speakers: Dict[str, SpeakerState]) -> Dict[str, list]:
        """Build a mapping of coordinator name -> list of non-coordinator member names."""
        groups: Dict[str, list] = {}
        seen_coords = set()
        for uid, state in speakers.items():
            if state.is_coordinator and state.group_id not in seen_coords:
                seen_coords.add(state.group_id)
                members = []
                for member_uid in state.group_members:
                    if member_uid != uid and member_uid in speakers:
                        members.append(speakers[member_uid].name)
                if members:
                    groups[state.name] = members
                else:
                    groups[state.name] = []
        return groups

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        item_id = event.item.id or ""
        if item_id.startswith("sp-"):
            uid = item_id[3:]
            self.selected_uid = uid
            self.post_message(SpeakerSelected(uid))
