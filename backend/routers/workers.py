from fastapi import APIRouter, Depends, Header
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.auth import validate_init_data
from backend.db import get_session
from backend.models import Payout, PayoutStatus, Task, Worker

router = APIRouter(prefix="/api", tags=["workers"])


async def get_current_worker(
    x_init_data: str = Header(...),
    session: AsyncSession = Depends(get_session),
) -> Worker:
    """Extract and validate worker from Telegram initData header."""
    user = validate_init_data(x_init_data)
    tg_id = user["id"]

    result = await session.execute(select(Worker).where(Worker.tg_id == tg_id))
    worker = result.scalar_one_or_none()

    if not worker:
        worker = Worker(
            tg_id=tg_id,
            username=user.get("username"),
            first_name=user.get("first_name"),
        )
        session.add(worker)
        await session.commit()
        await session.refresh(worker)

    return worker


@router.get("/me")
async def get_profile(worker: Worker = Depends(get_current_worker)):
    return {
        "tg_id": worker.tg_id,
        "username": worker.username,
        "first_name": worker.first_name,
        "wallet_address": worker.wallet_address,
        "rating": worker.rating,
        "is_active": worker.is_active,
        "joined_at": worker.joined_at.isoformat() if worker.joined_at else None,
    }


@router.get("/stats")
async def get_stats(
    worker: Worker = Depends(get_current_worker),
    session: AsyncSession = Depends(get_session),
):
    # Total earned (completed payouts)
    total_paid = await session.execute(
        select(func.coalesce(func.sum(Payout.amount_usd), 0)).where(
            Payout.worker_id == worker.id,
            Payout.status == PayoutStatus.completed,
        )
    )
    total_paid_usd = total_paid.scalar()

    # Pending (tasks not yet paid out)
    total_tasks = await session.execute(
        select(func.coalesce(func.sum(Task.amount_usd), 0)).where(
            Task.worker_id == worker.id
        )
    )
    total_tasks_usd = total_tasks.scalar()

    pending_usd = total_tasks_usd - total_paid_usd
    if pending_usd < 0:
        pending_usd = 0

    # Task count
    task_count = await session.execute(
        select(func.count(Task.id)).where(Task.worker_id == worker.id)
    )

    return {
        "total_earned_usd": round(total_paid_usd, 2),
        "pending_usd": round(pending_usd, 2),
        "total_tasks": task_count.scalar(),
    }
