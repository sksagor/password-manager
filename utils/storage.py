import json
import os
from typing import List, Dict

DATA_FILE = 'data/passwords.enc'
SALT_FILE = 'data/salt.bin'

def load_encrypted_data(filepath: str) -> bytes | None:
    """Loads encrypted data from a file."""
    if os.path.exists(filepath):
        with open(filepath, 'rb') as f:
            return f.read()
    return None

def save_encrypted_data(data: bytes, filepath: str):
    """Saves encrypted data to a file."""
    # Ensure the data directory exists
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'wb') as f:
        f.write(data)

def serialize_entries(entries: List[Dict[str, str]]) -> str:
    """Converts a list of password entries to a JSON string."""
    return json.dumps(entries)

def deserialize_entries(json_string: str) -> List[Dict[str, str]]:
    """Converts a JSON string back to a list of password entries."""
    return json.loads(json_string)

# Ensure data directory exists on first run
os.makedirs('data', exist_ok=True)