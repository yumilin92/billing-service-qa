"""
ORM models (how rows are stored) and Pydantic schemas (the API contract).

They are kept separate so storage can change without changing the API, and so
internal fields such as `paid_at` are never returned by accident.
"""
from __future__ import annotations

from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class InvoiceStatus(str, Enum):
    # str subclass so the status serialises as plain "ISSUED"/"PAID" in JSON
    ISSUED = "ISSUED"
    PAID = "PAID"


class Buyer(Base):
    __tablename__ = "buyers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    credit_limit: Mapped[int]  # whole yen

    invoices: Mapped[list["Invoice"]] = relationship(back_populates="buyer")


class Invoice(Base):
    __tablename__ = "invoices"

    id: Mapped[int] = mapped_column(primary_key=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("buyers.id"))
    amount: Mapped[int]  # whole yen
    issue_date: Mapped[date]
    due_date: Mapped[date]
    status: Mapped[InvoiceStatus] = mapped_column(default=InvoiceStatus.ISSUED)
    paid_at: Mapped[datetime | None] = mapped_column(default=None)

    buyer: Mapped["Buyer"] = relationship(back_populates="invoices")


class BuyerCreate(BaseModel):
    """Body for POST /buyers. Invalid input is rejected with 422."""
    name: str = Field(min_length=1, max_length=120)
    credit_limit: int = Field(ge=0, description="Whole yen, 0 or more")


class BuyerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    credit_limit: int


class BuyerCredit(BaseModel):
    """Response for GET /buyers/{id}/credit."""
    buyer_id: int
    credit_limit: int
    outstanding: int
    available: int


class InvoiceCreate(BaseModel):
    """Body for POST /invoices. Zero or negative amounts are rejected with 422."""
    buyer_id: int
    amount: int = Field(gt=0, description="Whole yen, must be positive")
    due_date: date


class InvoiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    buyer_id: int
    amount: int
    issue_date: date
    due_date: date
    status: InvoiceStatus
