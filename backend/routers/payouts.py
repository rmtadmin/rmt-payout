from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db import get_session
from backend.models import Payout, Worker
from backend.routers.workers import get_current_worker

router = APIRouter(prefix="/api", tags=["payouts"])


@router.get("/payouts")
async def get_payouts(
    worker: Worker = Depends(get_current_worker),
    session: AsyncSession = Depends(get_session),
    limit: int = 50,
    offset: int = 0,
):
    result = await session.execute(
        select(Payout)
        .where(Payout.worker_id == worker.id)
        .order_by(Payout.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    payouts = result.scalars().all()

    return [
        {
            "id": p.id,
            "amount_usd": p.amount_usd,
            "tx_hash": p.tx_hash,
            "status": p.status.value,
            "created_at": p.created_at.isoformat() if p.created_at else None,
            "completed_at": p.completed_at.isoformat() if p.completed_at else None,
            "tonviewer_url": f"https://tonviewer.com/transaction/{p.tx_hash}"
            if p.tx_hash
            else None,
        }
        for p in payouts
    ]
