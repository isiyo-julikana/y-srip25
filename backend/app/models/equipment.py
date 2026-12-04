from datetime import date
from sqlalchemy import String, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base

class Equipment(Base):
    __tablename__ = "equipment"

    id: Mapped[int] = mapped_column(primary_key=True)
    inventory_number: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(128))
    model: Mapped[str | None] = mapped_column(String(128), nullable=True)
    laboratory_id: Mapped[int] = mapped_column(ForeignKey("laboratories.id"))
    commissioning_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(32), default="in_use")
    note: Mapped[str | None] = mapped_column(String, nullable=True)

    laboratory: Mapped["Laboratory"] = relationship(back_populates="equipment")
