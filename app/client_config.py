
"""Load client-specific settings from YAML configuration."""

from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLIENT_CONFIG_PATH = PROJECT_ROOT / "config" / "client.yaml"


def load_client_config(config_path=None):
    """Load and validate the selected client configuration."""

    path = Path(config_path) if config_path else CLIENT_CONFIG_PATH

    if not path.exists():
        raise FileNotFoundError(
            f"Client configuration not found: {path}"
        )

    with path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}

    required_fields = [
        "client_name",
        "business_type",
        "city",
        "language",
        "timezone",
        "currency",
        "needs_approval",
    ]

    missing = [
        field for field in required_fields
        if field not in config
    ]

    if missing:
        raise ValueError(
            f"Missing client configuration fields: {missing}"
        )

    if not isinstance(config["needs_approval"], list):
        raise ValueError("needs_approval must be a YAML list")

    if not all(
        isinstance(item, str)
        for item in config["needs_approval"]
    ):
        raise ValueError(
            "Every needs_approval entry must be a string"
        )

    return config


def get_needs_approval():
    """Return approval-required tools for the active client."""
    return set(load_client_config()["needs_approval"])
