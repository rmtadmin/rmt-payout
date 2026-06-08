"""Weekly payout script — run via cron every Friday.

Collects pending amounts per worker and sends a batch request
to the configured payment provider.

Usage:
    python -m scripts.weekly_payout [--dry-run]
"""

import asyncio
import logging
import sys

from sqlalchemy import func, select

from backend.config import settings
from backend.db import async_session, init_db
from backend.models import Payout, PayoutStatus, Task, Worker
from backend.services.ton_payout import get_balance, request_batch_payout

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


async def collect_pending(session) -> list[dict]:
    """Calculate pending amount per worker (total tasks - total paid)."""
    paid_sub = (
        select(
            Payout.worker_id,
            func.coalesce(func.sum(Payout.amount_usd), 0).label("paid"),
        )
        .where(Payout.status == PayoutStatus.completed)
        .group_by(Payout.worker_id)
        .subquery()
    )

    result = await session.execute(
        select(
            Worker.id,
            Worker.tg_id,
            Worker.wallet_address,
            Worker.first_name,
            Worker.username,
            func.sum(Task.amount_usd).label("total_tasks"),
            func.coalesce(paid_sub.c.paid, 0).label("total_paid"),
        )
        .join(Task, Task.worker_id == Worker.id)
        .outerjoin(paid_sub, paid_sub.c.worker_id == Worker.id)
        .where(Worker.is_active == 1, Worker.wallet_address.isnot(None))
        .group_by(Worker.id)
    )

    pending = []
    for row in result:
        amount = round(row.total_tasks - row.total_paid, 2)
        if amount > 0:
            pending.append({
                "worker_id": row.id,
                "tg_id": row.tg_id,
                "wallet_address": row.wallet_address,
                "name": row.first_name or row.username or f"Worker #{row.id}",
                "amount_usd": amount,
            })

    return pending


async def main():
    dry_run = "--dry-run" in sys.argv
    await init_db()

    async with async_session() as session:
        pending = await collect_pending(session)

        if not pending:
            logger.info("No pending payouts.")
            return

        total = sum(p["amount_usd"] for p in pending)
        logger.info("Pending: %d workers, total $%.2f", len(pending), total)

        for p in pending:
            logger.info(
                "  %s: $%.2f -> %s",
                p["name"], p["amount_usd"], p["wallet_address"][:16] + "...",
            )

        if dry_run:
            logger.info("DRY RUN — nothing sent.")
            return

        # Check balance
        try:
            balance = await get_balance()
            logger.info("Provider balance: %s", balance)
        except Exception as e:
            logger.warning("Could not check balance: %s", e)

        # Create pending payout records
        for p in pending:
            record = Payout(
                worker_id=p["worker_id"],
                amount_usd=p["amount_usd"],
                status=PayoutStatus.pending,
            )
            session.add(record)
        await session.commit()

        # Send to payment provider
        result = await request_batch_payout(pending)
        logger.info("Batch requested: %s", result)


if __name__ == "__main__":
    asyncio.run(main())
