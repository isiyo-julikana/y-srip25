from sqlalchemy import String, Numeric, ForeignKey, CheckConstraint, Date, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import date, datetime
from app.db.session import Base

class Material(Base):
    __tablename__ = "materials"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), index=True)
    unit: Mapped[str] = mapped_column(String(16))
    min_stock: Mapped[float] = mapped_column(Numeric(12, 3), default=0)
    current_stock: Mapped[float] = mapped_column(Numeric(12, 3), default=0)

    transactions: Mapped[list["MaterialTransaction"]] = relationship(back_populates="material")

    __table_args__ = (
        CheckConstraint('current_stock >= 0', name='check_current_stock_positive'),
        CheckConstraint('min_stock >= 0', name='check_min_stock_positive'),
    )

class MaterialTransaction(Base):
    __tablename__ = "material_transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id"))
    type: Mapped[str] = mapped_column(String(16)) 
    quantity: Mapped[float] = mapped_column(Numeric(12, 3))
    date: Mapped[date] = mapped_column(Date)
    laboratory_id: Mapped[int] = mapped_column(ForeignKey("laboratories.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    usage_request_id: Mapped[int | None] = mapped_column(ForeignKey("usage_requests.id"), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    material: Mapped["Material"] = relationship(back_populates="transactions")

    __table_args__ = (
        CheckConstraint('quantity > 0', name='check_quantity_positive'),
        CheckConstraint("type IN ('income', 'outcome')", name='check_transaction_type'),
    )
