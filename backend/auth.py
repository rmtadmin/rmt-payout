"""Telegram Mini App initData validation.

Reference: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
"""

import hashlib
import hmac
import json
from urllib.parse import parse_qs

from fastapi import HTTPException

from backend.config import settings


def validate_init_data(init_data: str) -> dict:
    """Validate Telegram WebApp initData and return user info.

    The algorithm:
    1. Parse the query string
    2. Sort all params except 'hash' alphabetically
    3. Create data_check_string: "key=value\nkey=value\n..."
    4. secret_key = HMAC-SHA256("WebAppData", bot_token)
    5. hash = HMAC-SHA256(secret_key, data_check_string)
    6. Compare with provided hash
    """
    parsed = parse_qs(init_data, keep_blank_values=True)

    if "hash" not in parsed:
        raise HTTPException(status_code=401, detail="Missing hash")

    received_hash = parsed.pop("hash")[0]

    # Build data_check_string: sorted key=value pairs joined by \n
    data_check_parts = []
    for key in sorted(parsed.keys()):
        val = parsed[key][0]
        data_check_parts.append(f"{key}={val}")
    data_check_string = "\n".join(data_check_parts)

    # Compute expected hash
    secret_key = hmac.new(
        b"WebAppData", settings.bot_token.encode(), hashlib.sha256
    ).digest()
    expected_hash = hmac.new(
        secret_key, data_check_string.encode(), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(received_hash, expected_hash):
        raise HTTPException(status_code=401, detail="Invalid initData")

    # Extract user
    user_data = parsed.get("user", [None])[0]
    if not user_data:
        raise HTTPException(status_code=401, detail="No user in initData")

    return json.loads(user_data)
