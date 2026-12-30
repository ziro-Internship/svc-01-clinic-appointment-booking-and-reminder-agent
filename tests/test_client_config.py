
import yaml

from app.client_config import load_client_config


def test_client_configuration_swap(tmp_path):
    """Verify the agent can load a second client's settings."""

    second_client = {
        "client_name": "Green Valley Clinic",
        "business_type": "clinic",
        "city": "Bengaluru",
        "language": "en",
        "timezone": "Asia/Kolkata",
        "contact_hours": "08:00-20:00",
        "currency": "INR",
        "needs_approval": [
            "send_message",
            "book_appointment",
        ],
    }

    config_path = tmp_path / "client.yaml"

    with config_path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(second_client, file)

    loaded = load_client_config(config_path)

    assert loaded["client_name"] == "Green Valley Clinic"
    assert loaded["city"] == "Bengaluru"
    assert loaded["needs_approval"] == [
        "send_message",
        "book_appointment",
    ]


def test_active_client_remains_unchanged():
    """Verify the default client remains Sunrise Clinic."""

    config = load_client_config()

    assert config["client_name"] == "Sunrise Clinic"
    assert config["city"] == "Hyderabad"
