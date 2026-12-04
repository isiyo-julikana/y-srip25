from datetime import date, datetime
from typing import List, Optional
from sqlalchemy import String, Integer, Boolean, Date, DateTime, ForeignKey, CheckConstraint, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(128), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    requests: Mapped[List["UsageRequest"]] = relationship(
        back_populates="user", 
        foreign_keys="UsageRequest.user_id"
    )

    __table_args__ = (
        CheckConstraint("role IN ('lab_assistant', 'head')", name="check_user_role"),
    )

class Laboratory(Base):
    __tablename__ = "laboratories"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String(255))

    equipment: Mapped[List["Equipment"]] = relationship(back_populates="laboratory")

class Equipment(Base):
    __tablename__ = "equipment"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    inventory_number: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    model: Mapped[Optional[str]] = mapped_column(String(128))
    laboratory_id: Mapped[int] = mapped_column(ForeignKey("laboratories.id"), nullable=False)
    commissioning_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="in_use")
    note: Mapped[Optional[str]] = mapped_column(Text)

    laboratory: Mapped["Laboratory"] = relationship(back_populates="equipment")
    requests: Mapped[List["UsageRequest"]] = relationship(back_populates="equipment")

    __table_args__ = (CheckConstraint("status IN ('in_use', 'under_repair', 'written_off')", name="check_equipment_status"),)

class Material(Base):
    __tablename__ = "materials"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    unit: Mapped[str] = mapped_column(String(16), nullable=False)
    min_stock: Mapped[float] = mapped_column(Numeric(12, 3), default=0)
    current_stock: Mapped[float] = mapped_column(Numeric(12, 3), default=0)

    transactions: Mapped[List["MaterialTransaction"]] = relationship(back_populates="material")

    __table_args__ = (
        CheckConstraint("current_stock >= 0", name="check_current_stock_positive"),
        CheckConstraint("min_stock >= 0", name="check_min_stock_positive"),
    )

class UsageRequest(Base):
    __tablename__ = "usage_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    equipment_id: Mapped[int] = mapped_column(ForeignKey("equipment.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    start_datetime: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_datetime: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    purpose: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(16), default="pending")
    decision_comment: Mapped[Optional[str]] = mapped_column(Text)
    decided_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    decided_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    equipment: Mapped["Equipment"] = relationship(back_populates="requests")
    user: Mapped["User"] = relationship(foreign_keys=[user_id], back_populates="requests")
    decider: Mapped[Optional["User"]] = relationship(foreign_keys=[decided_by])
    transactions: Mapped[List["MaterialTransaction"]] = relationship(back_populates="usage_request")

    __table_args__ = (
        CheckConstraint("end_datetime > start_datetime", name="check_dates"),
        CheckConstraint("status IN ('pending', 'approved', 'rejected', 'completed')", name="check_request_status"),
    )

class MaterialTransaction(Base):
    __tablename__ = "material_transactions"
    id: Mapped[int] = mapped_column(primary_key=True)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id"), nullable=False)
    type: Mapped[str] = mapped_column(String(16), nullable=False)
    quantity: Mapped[float] = mapped_column(Numeric(12, 3), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    laboratory_id: Mapped[int] = mapped_column(ForeignKey("laboratories.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    usage_request_id: Mapped[Optional[int]] = mapped_column(ForeignKey("usage_requests.id"))
    note: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    material: Mapped["Material"] = relationship(back_populates="transactions")
    usage_request: Mapped[Optional["UsageRequest"]] = relationship(back_populates="transactions")

    __table_args__ = (
        CheckConstraint("quantity > 0", name="check_quantity_positive"),
        CheckConstraint("type IN ('income', 'outcome')", name="check_transaction_type"),
    )
