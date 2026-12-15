import os
import requests
from dotenv import load_dotenv


load_dotenv()


def get_airtable_config():
    """Read Airtable configuration from environment variables."""

    token = os.getenv("AIRTABLE_TOKEN")
    base_id = os.getenv("AIRTABLE_BASE_ID")
    table_name = os.getenv("AIRTABLE_TABLE_NAME")

    if not token or not base_id or not table_name:
        raise ValueError(
            "Airtable configuration is incomplete. "
            "Check your .env file."
        )

    return token, base_id, table_name


def find_existing_fingerprint(fingerprint, mock_mode=True):
    """Check whether a contract fingerprint already exists."""

    if not fingerprint:
        raise ValueError("Contract fingerprint is required.")

    if mock_mode:
        return False

    token, base_id, table_name = get_airtable_config()

    url = (
        f"https://api.airtable.com/v0/"
        f"{base_id}/{table_name}"
    )

    headers = {
        "Authorization": f"Bearer {token}"
    }

    params = {
        "filterByFormula": (
            f"{{Contract Fingerprint}}='{fingerprint}'"
        ),
        "maxRecords": 1,
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30,
    )

    response.raise_for_status()

    records = response.json().get("records", [])

    return len(records) > 0


def create_airtable_record(record, mock_mode=True):
    """Create a contract assessment record in Airtable."""

    if not isinstance(record, dict) or not record:
        raise ValueError("A valid record is required.")

    if mock_mode:
        return {
            "success": True,
            "mock": True,
            "record": record,
        }

    token, base_id, table_name = get_airtable_config()

    url = (
        f"https://api.airtable.com/v0/"
        f"{base_id}/{table_name}"
    )

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    payload = {
        "fields": record
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30,
    )

    response.raise_for_status()

    return response.json()