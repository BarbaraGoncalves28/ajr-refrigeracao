import uuid
from datetime import date

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.mixins import TimestampMixin


class Equipment(TimestampMixin, Base):
    __tablename__ = "equipment"

    __table_args__ = (
        UniqueConstraint(
            "customer_id",
            "serial_number",
            name="uq_equipment_customer_serial",
        ),
        CheckConstraint(
            "capacity_btu IS NULL OR capacity_btu > 0",
            name="positive_capacity_btu",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
    )
    customer_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    equipment_type_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("equipment_types.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    address_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("customer_addresses.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    brand: Mapped[str | None] = mapped_column(String(100))
    model: Mapped[str | None] = mapped_column(String(120))
    serial_number: Mapped[str | None] = mapped_column(String(120))
    capacity_btu: Mapped[int | None] = mapped_column(Integer)
    refrigerant: Mapped[str | None] = mapped_column(String(40))
    installation_date: Mapped[date | None] = mapped_column(Date)
    location_description: Mapped[str | None] = mapped_column(String(180))
    notes: Mapped[str | None] = mapped_column(Text)

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=true(),
        nullable=False,
    )

    customer: Mapped["Customer"] = relationship(
        back_populates="equipment",
    )
    equipment_type: Mapped["EquipmentType"] = relationship(
        back_populates="equipment",
    )
    address: Mapped["CustomerAddress | None"] = relationship(
        back_populates="equipment",
    )
