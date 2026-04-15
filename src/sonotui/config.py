"""Configuration loading for sonotui."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

CONFIG_DIR = Path.home() / ".config" / "sonotui"
CONFIG_FILE = CONFIG_DIR / "config.toml"


@dataclass
class Config:
    volume_step: int = 5
    discovery_interval: int = 30
    default_speaker: str = ""
    spotify_client_id: str = ""
    spotify_client_secret: str = ""
    presets: List[Dict] = field(default_factory=list)


def load_config() -> Config:
    config = Config()
    if not CONFIG_FILE.exists():
        return config
    try:
        try:
            import tomllib
        except ModuleNotFoundError:
            import tomli as tomllib  # type: ignore[no-redef]
        with open(CONFIG_FILE, "rb") as f:
            data = tomllib.load(f)
        prefs = data.get("preferences", {})
        config.volume_step = prefs.get("volume_step", config.volume_step)
        config.discovery_interval = prefs.get("discovery_interval", config.discovery_interval)
        config.default_speaker = prefs.get("default_speaker", config.default_speaker)
        spotify = data.get("spotify", {})
        config.spotify_client_id = spotify.get("client_id", "")
        config.spotify_client_secret = spotify.get("client_secret", "")
        config.presets = data.get("presets", [])
    except Exception:
        pass
    return config
