import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db import get_session
from backend.models import Worker
from backend.routers.workers import get_current_worker

router = APIRouter(prefix="/api/wallet", tags=["wallet"])

# TON address: raw (0:hex64) or user-friendly (EQ.../UQ... base64, 48 chars)
TON_ADDRESS_RE = re.compile(r"^(0:[a-fA-F0-9]{64}|[EU]Q[A-Za-z0-9_\-]{46})$")


class WalletConnect(BaseModel):
    address: str


@router.get("")
async def get_wallet(worker: Worker = Depends(get_current_worker)):
    return {
        "wallet_address": worker.wallet_address,
        "connected": worker.wallet_address is not None,
    }


@router.post("/connect")
async def connect_wallet(
    data: WalletConnect,
    worker: Worker = Depends(get_current_worker),
    session: AsyncSession = Depends(get_session),
):
    if not TON_ADDRESS_RE.match(data.address):
        raise HTTPException(status_code=400, detail="Invalid TON address format")

    worker.wallet_address = data.address
    await session.commit()

    return {"ok": True, "wallet_address": worker.wallet_address}
