"""Payment provider client.

Sends payout requests to the configured payment provider.
The provider handles wallet management, transaction signing,
and confirmation flow. This module is provider-agnostic.
"""

import logging

import httpx

from backend.config import settings

logger = logging.getLogger(__name__)


async def _request(method: str, path: str, **kwargs) -> dict:
    if not settings.payment_provider_url:
        raise RuntimeError("PAYMENT_PROVIDER_URL not configured")

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.request(
            method,
            f"{settings.payment_provider_url}{path}",
            headers={"Authorization": f"Bearer {settings.payment_provider_key}"},
            **kwargs,
        )
        resp.raise_for_status()
        return resp.json()


async def request_batch_payout(items: list[dict]) -> dict:
    """Request a batch payout from the payment provider.

    Args:
        items: list of {worker_id, wallet_address, amount_usd, tg_id, name}

    Returns:
        Provider response (typically {batch_id, status})
    """
    result = await _request("POST", "/payouts/batch", json={"items": items})
    logger.info("Batch payout requested: %s", result.get("batch_id", "unknown"))
    return result


async def get_batch_status(batch_id: str) -> dict:
    """Check status of a payout batch."""
    return await _request("GET", f"/payouts/{batch_id}")


async def get_balance() -> dict:
    """Get provider wallet balance."""
    return await _request("GET", "/balance")
