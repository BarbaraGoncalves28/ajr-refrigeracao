import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.mixins import TimestampMixin


class WorkOrder(TimestampMixin, Base):
    __tablename__ = "work_orders"
    __table_args__ = (
        CheckConstraint(
            "status IN ('open', 'scheduled', 'in_progress', "
            "'waiting_approval', 'waiting_parts', 'completed', 'cancelled')",
            name="valid_work_order_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    customer_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    equipment_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("equipment.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    quote_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("quotes.id", ondelete="RESTRICT"),
        nullable=True,
        unique=True,
    )

    order_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="open", nullable=False)

    service_description: Mapped[str] = mapped_column(Text, nullable=False)
    diagnosis: Mapped[str | None] = mapped_column(Text)
    performed_services: Mapped[str | None] = mapped_column(Text)
    technical_notes: Mapped[str | None] = mapped_column(Text)

    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    next_maintenance_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    customer: Mapped["Customer"] = relationship()
    equipment: Mapped["Equipment | None"] = relationship()
    quote: Mapped["Quote | None"] = relationship(back_populates="work_order")

    items: Mapped[list["WorkOrderItem"]] = relationship(
        back_populates="work_order",
        cascade="all, delete-orphan",
    )
    appointments: Mapped[list["Appointment"]] = relationship(
        back_populates="work_order",
    )
    attachments: Mapped[list["WorkOrderAttachment"]] = relationship(
        back_populates="work_order",
        cascade="all, delete-orphan",
    )


class WorkOrderItem(TimestampMixin, Base):
    __tablename__ = "work_order_items"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="positive_work_order_item_quantity"),
        CheckConstraint("unit_price >= 0", name="nonnegative_work_order_item_price"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    work_order_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("work_orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    service_catalog_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("service_catalog.id", ondelete="SET NULL"),
        nullable=True,
    )

    description: Mapped[str] = mapped_column(String(255), nullable=False)
    item_type: Mapped[str] = mapped_column(String(30), default="service", nullable=False)
    quantity: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, default=Decimal("1.00")
    )
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    work_order: Mapped["WorkOrder"] = relationship(back_populates="items")
    service: Mapped["ServiceCatalog | None"] = relationship()
