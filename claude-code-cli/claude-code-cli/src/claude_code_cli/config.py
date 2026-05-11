"""Configuration management for gitmcp_io-mcp-cli."""

import json
import os
import sys
from pathlib import Path
from typing import Any


DEFAULT_CONFIG: dict[str, Any] = {
    "base_url": "https://gitmcp.io/sse/anthropics/claude-code",
    "timeout": 30,
    "auth_type": "none",
    "auth_token": None,
    "custom_headers": {},
}


def get_config_path() -> Path:
    """Get configuration file path.

    Returns:
        Path to config file
    """
    if sys.platform == "win32":
        # Windows: AppData\Roaming
        config_dir = Path(os.getenv("APPDATA", Path.home() / "AppData" / "Roaming"))
    elif sys.platform == "darwin":
        # macOS: ~/Library/Application Support
        config_dir = Path.home() / "Library" / "Application Support"
    else:
        # Linux and others: XDG_CONFIG_HOME or ~/.config
        config_dir = Path(os.getenv("XDG_CONFIG_HOME", Path.home() / ".config"))

    return config_dir / "claude-code-cli" / "config.json"


def load_config() -> dict[str, Any]:
    """Load configuration from file.

    Returns:
        Configuration dict
    """
    config_path = get_config_path()

    if not config_path.exists():
        return DEFAULT_CONFIG.copy()

    try:
        # Try multiple encodings for config file
        encodings = ["utf-8", "gbk", "gb2312", "latin-1"]
        for encoding in encodings:
            try:
                with open(config_path, "r", encoding=encoding) as f:
                    config = json.load(f)
                    # Merge with defaults
                    return {**DEFAULT_CONFIG, **config}
            except (UnicodeDecodeError, json.JSONDecodeError):
                continue
        return DEFAULT_CONFIG.copy()
    except Exception:
        return DEFAULT_CONFIG.copy()


def save_config(config: dict[str, Any]) -> None:
    """Save configuration to file.

    Args:
        config: Configuration to save
    """
    config_path = get_config_path()
    config_path.parent.mkdir(parents=True, exist_ok=True)

    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
