import enum
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class PayoutStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class Worker(Base):
    __tablename__ = "workers"

    id = Column(Integer, primary_key=True)
    tg_id = Column(BigInteger, unique=True, nullable=False, index=True)
    username = Column(String(255), nullable=True)
    first_name = Column(String(255), nullable=True)
    wallet_address = Column(String(128), nullable=True)
    rating = Column(Float, default=0.0)
    is_active = Column(Integer, default=1)
    joined_at = Column(DateTime, default=func.now())

    tasks = relationship("Task", back_populates="worker")
    payouts = relationship("Payout", back_populates="worker")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False)
    amount_usd = Column(Float, nullable=False)
    description = Column(Text, nullable=True)
    completed_at = Column(DateTime, default=func.now())

    worker = relationship("Worker", back_populates="tasks")


class Payout(Base):
    __tablename__ = "payouts"

    id = Column(Integer, primary_key=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False)
    amount_usd = Column(Float, nullable=False)
    tx_hash = Column(String(128), nullable=True)
    status = Column(Enum(PayoutStatus), default=PayoutStatus.pending)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())
    completed_at = Column(DateTime, nullable=True)

    worker = relationship("Worker", back_populates="payouts")
